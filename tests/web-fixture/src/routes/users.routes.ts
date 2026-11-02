import { Router } from 'express';
import { UsersController } from '../controllers/users.controller.js';

export function usersRoutes(controller: UsersController): Router {
  const router = Router();
  router.get('/users/:id', (req, res) => controller.show(req, res));
  return router;
}
