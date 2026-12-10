import { Badge } from '@/components/ui/badge'
import type { Expense } from '@/expenses'
import { formatMoney } from '@/lib/money'

type ExpenseListProps = {
  expenses: Expense[]
}

export function ExpenseList({ expenses }: ExpenseListProps) {
  return (
    <ul className="divide-y" aria-label="Expenses">
      {expenses.map((expense) => (
        <li key={expense.id} className="flex items-center gap-3 py-3">
          <div className="flex min-w-0 flex-1 flex-col gap-1">
            <span className="truncate font-medium">{expense.name}</span>
            <Badge variant="secondary">{expense.category}</Badge>
          </div>
          <span className="tabular-nums">{formatMoney(expense.amountCents)}</span>
        </li>
      ))}
    </ul>
  )
}
