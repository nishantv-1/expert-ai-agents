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
  constructor(private readonly store: ReservationStore) {}

  async reserve(resource: string, customer: string): Promise<Reservation> {
    if ((await this.store.count(resource)) >= 1) {
      throw new CapacityExceeded("Resource already reserved");
    }
    return this.store.insert(resource, customer);
  }
}
