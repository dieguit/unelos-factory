import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { categories, type Category, type Expense } from '@/expenses'

type AddExpenseSheetProps = {
  onAdd: (expense: Expense) => void
}

export function AddExpenseSheet({ onAdd }: AddExpenseSheetProps) {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [amount, setAmount] = useState('')
  const [category, setCategory] = useState<Category>('Food')
  const amountCents = Math.round(Number(amount) * 100)
  const valid = name.trim() !== '' && Number.isFinite(amountCents) && amountCents > 0

  function submit(event: FormEvent) {
    event.preventDefault()
    if (!valid) return
    onAdd({ id: crypto.randomUUID(), name: name.trim(), category, amountCents })
    setName('')
    setAmount('')
    setOpen(false)
  }

  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger render={<Button />}>Add expense</SheetTrigger>
      <SheetContent>
        <form onSubmit={submit} className="flex h-full flex-col">
          <SheetHeader>
            <SheetTitle>Add expense</SheetTitle>
            <SheetDescription>It counts towards this month's total.</SheetDescription>
          </SheetHeader>
          <div className="flex flex-col gap-4 px-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="expense-name">Name</Label>
              <Input id="expense-name" value={name} onChange={(event) => setName(event.target.value)} />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="expense-amount">Amount</Label>
              <Input
                id="expense-amount"
                inputMode="decimal"
                value={amount}
                onChange={(event) => setAmount(event.target.value)}
              />
            </div>
            <div className="flex flex-col gap-2">
              <Label htmlFor="expense-category">Category</Label>
              <select
                id="expense-category"
                className="h-8 rounded-lg border border-input bg-transparent px-2.5 text-sm"
                value={category}
                onChange={(event) => setCategory(event.target.value as Category)}
              >
                {categories.map((option) => (
                  <option key={option}>{option}</option>
                ))}
              </select>
            </div>
          </div>
          <SheetFooter>
            <Button type="submit" disabled={!valid}>
              Save
            </Button>
          </SheetFooter>
        </form>
      </SheetContent>
    </Sheet>
  )
}
