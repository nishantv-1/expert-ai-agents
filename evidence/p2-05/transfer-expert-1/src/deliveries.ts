export interface Receipt {
  tenant: string;
  event: string;
  acknowledgement: string;
}

export interface DeliveryJournal {
  find(tenant: string, event: string): Promise<Receipt | undefined>;
  save(receipt: Receipt): Promise<void>;
}

export interface NotificationGateway {
  emit(tenant: string, event: string): Promise<string>;
}

export class DeliveryReceiver {
  private readonly pending = new Map<string, Promise<Receipt>>();

  constructor(
    private readonly journal: DeliveryJournal,
    private readonly gateway: NotificationGateway,
  ) {}

  async receive(tenant: string, event: string): Promise<Receipt> {
    const key = JSON.stringify([tenant, event]);
    const active = this.pending.get(key);
    if (active) return active;

    // Publish ownership before invoking any adapter, including journal.find.
    const operation = Promise.resolve().then(() => this.deliver(tenant, event));
    this.pending.set(key, operation);
    try {
      return await operation;
    } finally {
      if (this.pending.get(key) === operation) this.pending.delete(key);
    }
  }

  private async deliver(tenant: string, event: string): Promise<Receipt> {
    const saved = await this.journal.find(tenant, event);
    if (saved) return saved;

    const acknowledgement = await this.gateway.emit(tenant, event);
    const receipt = { tenant, event, acknowledgement };
    await this.journal.save(receipt);
    return receipt;
  }
}
