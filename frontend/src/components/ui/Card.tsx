import { clsx } from 'clsx'

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  elevated?: boolean
}

export default function Card({ className, elevated, ...props }: CardProps) {
  return (
    <div
      className={clsx(
        'rounded-xl border border-bg-border',
        elevated ? 'bg-bg-elevated' : 'bg-bg-card',
        className
      )}
      {...props}
    />
  )
}
