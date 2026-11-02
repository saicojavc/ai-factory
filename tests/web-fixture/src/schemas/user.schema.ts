import { z } from 'zod';

export const userParams = z.object({ id: z.string().uuid() });
