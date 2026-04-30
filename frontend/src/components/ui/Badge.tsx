import { clsx } from 'clsx'
import { STATUS_BG } from '@/utils/constants'

interface BadgeProps {
  status: string
  label?: string
}

export default function Badge({ status, label }: BadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium uppercase tracking-wide',
        STATUS_BG[status] ?? 'bg-gray-700 text-gray-300'
      )}
    >
      <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-current" />
      {label ?? status}
    </span>
  )
}
