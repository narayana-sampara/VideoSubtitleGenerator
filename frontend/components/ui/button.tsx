import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import type * as React from "react";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "focus-ring inline-flex min-h-11 items-center justify-center gap-2 rounded-2xl px-5 py-2.5 text-sm font-semibold transition duration-200 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        primary:
          "bg-sunrise text-ink shadow-warm hover:-translate-y-0.5 hover:bg-sunrise/90",
        secondary:
          "border border-white/12 bg-white/8 text-cream backdrop-blur hover:bg-white/14",
        ghost:
          "text-cream/78 hover:bg-white/8 hover:text-cream",
        dark:
          "bg-ink text-cream shadow-soft hover:-translate-y-0.5 hover:bg-ink/88",
        light:
          "border border-line/80 bg-white text-ink shadow-sm hover:-translate-y-0.5 hover:border-sunrise/50"
      },
      size: {
        sm: "min-h-9 rounded-xl px-3 py-2 text-xs",
        md: "min-h-11 px-5 py-2.5",
        lg: "min-h-12 px-6 py-3 text-base",
        icon: "h-11 w-11 rounded-2xl p-0"
      }
    },
    defaultVariants: {
      variant: "primary",
      size: "md"
    }
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

export function Button({ className, variant, size, asChild = false, ...props }: ButtonProps) {
  const Comp = asChild ? Slot : "button";
  return <Comp className={cn(buttonVariants({ variant, size, className }))} {...props} />;
}

export { buttonVariants };
