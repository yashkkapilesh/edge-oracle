// Tiny sample front-end snippet used by `edge-oracle --code examples/code` (never executed).
import { z } from "zod";

export enum OrderStatus {
  Pending = "pending",
  Paid = "paid",
  Refunded = "refunded",
  Cancelled = "cancelled",
}

export type PaymentState = "authorized" | "captured" | "failed";

export const applyCouponSchema = z.object({
  couponCode: z.string().trim().min(3).max(16),
  email: z.string().email().max(254),
  quantity: z.number().int().min(1).max(20),
});
