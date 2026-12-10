import { useState } from 'react'

import { AddExpenseSheet } from '@/components/AddExpenseSheet'
import { ExpenseList } from '@/components/ExpenseList'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { initialExpenses, type Expense } from '@/expenses'
import { formatMoney } from '@/lib/money'

export function App() {
  const [expenses, setExpenses] = useState<Expense[]>(initialExpenses)
  const total = expenses.reduce((sum, expense) => sum + expense.amountCents, 0)

  return (
    <main className="mx-auto flex max-w-2xl flex-col gap-4 p-4 sm:p-8">
      <header className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">Expenses</h1>
        <AddExpenseSheet onAdd={(expense) => setExpenses((current) => [...current, expense])} />
      </header>
      <Card>
        <CardHeader>
          <CardDescription>Total this month</CardDescription>
          <CardTitle className="text-3xl" data-testid="total">
            {formatMoney(total)}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ExpenseList expenses={expenses} />
        </CardContent>
      </Card>
    </main>
  )
}
