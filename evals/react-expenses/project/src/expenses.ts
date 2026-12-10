export type Category = 'Housing' | 'Food' | 'Transport' | 'Fun'

export const categories: Category[] = ['Housing', 'Food', 'Transport', 'Fun']

export type Expense = {
  id: string
  name: string
  category: Category
  amountCents: number
}

export const initialExpenses: Expense[] = [
  { id: 'rent', name: 'Rent', category: 'Housing', amountCents: 120000 },
  { id: 'groceries', name: 'Groceries', category: 'Food', amountCents: 38550 },
  { id: 'bus-pass', name: 'Bus pass', category: 'Transport', amountCents: 6000 },
  { id: 'cinema', name: 'Cinema with friends and popcorn for everyone', category: 'Fun', amountCents: 4275 },
]
