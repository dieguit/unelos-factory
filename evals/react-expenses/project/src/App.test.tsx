import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import { App } from '@/App'

test('adding an expense updates the list and the total', async () => {
  const user = userEvent.setup()
  render(<App />)
  expect(screen.getByTestId('total')).toHaveTextContent('$1,688.25')

  await user.click(screen.getByRole('button', { name: 'Add expense' }))
  await user.type(screen.getByLabelText('Name'), 'Coffee')
  await user.type(screen.getByLabelText('Amount'), '3.50')
  await user.click(screen.getByRole('button', { name: 'Save' }))

  expect(within(screen.getByRole('list', { name: 'Expenses' })).getByText('Coffee')).toBeInTheDocument()
  expect(screen.getByTestId('total')).toHaveTextContent('$1,691.75')
})
