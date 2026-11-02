import { UsersRepository } from '../repositories/users.repository.js';
import type { User } from '../models/user.js';

export class UsersService {
  constructor(private readonly repo: UsersRepository) {}

  async get(id: string): Promise<User> {
    const user = await this.repo.findById(id);
    if (!user) throw new Error('user_not_found');
    return user;
  }
}
