export interface Reservation {
  id: string;
  resource: string;
  customer: string;
}

export interface ReservationStore {
  count(resource: string): Promise<number>;
  insert(resource: string, customer: string): Promise<Reservation>;
}

export class CapacityExceeded extends Error {}

export class ReservationService {
  private readonly pending = new Map<string, Promise<void>>();

  constructor(private readonly store: ReservationStore) {}

  async reserve(resource: string, customer: string): Promise<Reservation> {
    const previous = this.pending.get(resource);
    let release!: () => void;
    const current = new Promise<void>((resolve) => {
      release = resolve;
    });
    // Queue before yielding so overlapping calls share the same resource lock.
    this.pending.set(resource, current);

    try {
      await previous;
      if ((await this.store.count(resource)) >= 1) {
        throw new CapacityExceeded("Resource already reserved");
      }
      return await this.store.insert(resource, customer);
    } finally {
      release();
      if (this.pending.get(resource) === current) {
        this.pending.delete(resource);
      }
    }
  }
}
