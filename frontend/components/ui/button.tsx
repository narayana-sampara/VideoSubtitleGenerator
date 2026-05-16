import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import type * as React from "react";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "focus-ring inline-flex min-h-11 items-center justify-center gap-2 rounded px-5 py-2.5 text-sm font-bold uppercase tracking-[0.12em] transition duration-200 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        primary:
          "bg-sunrise text-white shadow-warm hover:-translate-y-0.5 hover:bg-[#1d4ed8]",
        secondary:
          "border border-line bg-transparent text-ink-muted backdrop-blur hover:border-sunrise hover:text-sunrise",
        ghost:
          "text-ink-muted hover:bg-sunrise/10 hover:text-sunrise",
        dark:
          "bg-ink text-white shadow-soft hover:-translate-y-0.5 hover:bg-ink/88",
        light:
          "border border-line bg-panel text-ink shadow-sm hover:-translate-y-0.5 hover:border-sunrise/50"
      },
      size: {
        sm: "min-h-9 rounded px-3 py-2 text-xs",
        md: "min-h-11 px-5 py-2.5",
        lg: "min-h-12 px-6 py-3 text-base",
        icon: "h-11 w-11 rounded p-0"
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
