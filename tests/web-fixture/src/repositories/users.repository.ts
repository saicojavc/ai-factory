import type { Kysely } from 'kysely';
import type { User } from '../models/user.js';

export class UsersRepository {
  constructor(private readonly db: Kysely<{ users: User }>) {}

  async findById(id: string): Promise<User | null> {
    return this.db.selectFrom('users').selectAll().where('id', '=', id).executeTakeFirst() ?? null;
  }
}
