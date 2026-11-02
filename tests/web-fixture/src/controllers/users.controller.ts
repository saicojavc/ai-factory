import type { Request, Response } from 'express';
import { userParams } from '../schemas/user.schema.js';
import type { UsersService } from '../services/users.service.js';

export class UsersController {
  constructor(private readonly service: UsersService) {}

  async show(req: Request, res: Response): Promise<void> {
    const { id } = userParams.parse(req.params);
    const user = await this.service.get(id);
    res.render('users/show', { user });
  }
}
