import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'

const dataset = { id: 1, name: 'iris.csv', rows: 150, columns: 5, column_names: ['a', 'b', 'species'], uploaded_at: '2026-01-01' }
const catalogue = {
  classification: [
    { id: 'random_forest', framework: 'scikit-learn', available: true },
    { id: 'pytorch_mlp', framework: 'pytorch', available: true },
    { id: 'tensorflow_mlp', framework: 'tensorflow', available: false },
  ],
  regression: [{ id: 'linear_regression', framework: 'scikit-learn', available: true }],
}
const experiment = {
  id: 9, dataset: 1, dataset_name: 'iris.csv', target_column: 'species', algorithm: 'pytorch_mlp',
  task: 'classification', metrics: { accuracy: 0.9333, test_samples: 30 }, details: { framework: 'pytorch' }, created_at: '2026-01-01',
}

let experiments: unknown[]
let calls: { url: string; init?: RequestInit }[]

beforeEach(() => {
  experiments = []
  calls = []
  vi.stubGlobal('fetch', vi.fn(async (url: string, init?: RequestInit) => {
    calls.push({ url, init })
    const json = (body: unknown, ok = true) => ({ ok, json: async () => body })
    if (url.endsWith('/datasets/') ) return json([dataset])
    if (url.endsWith('/preview/')) return json({ columns: ['a', 'b', 'species'], rows: [{ a: 1, b: 2, species: 'setosa' }] })
    if (url.endsWith('/algorithms/')) return json(catalogue)
    if (url.endsWith('/experiments/') && init?.method === 'POST') { experiments = [experiment]; return json(experiment) }
    if (url.endsWith('/experiments/')) return json(experiments)
    return json({ error: 'unexpected ' + url }, false)
  }))
})
afterEach(() => vi.unstubAllGlobals())

describe('App', () => {
  it('shows uploaded datasets and a preview of the selected one', async () => {
    render(<App />)
    expect(await screen.findByText('setosa')).toBeInTheDocument()
    expect(screen.getAllByText('iris.csv').length).toBeGreaterThan(0)
    expect(screen.getByText('150 rows · 5 columns')).toBeInTheDocument()
  })

  it('lists PyTorch and TensorFlow options and disables ones that are not installed', async () => {
    render(<App />)
    await screen.findByText('setosa')
    expect(await screen.findByRole('option', { name: /Pytorch MLP · pytorch/i })).toBeEnabled()
    expect(screen.getByRole('option', { name: /Tensorflow MLP · tensorflow \(not installed\)/i })).toBeDisabled()
  })

  it('trains a model and shows the saved experiment', async () => {
    const user = userEvent.setup()
    render(<App />)
    await screen.findByText('setosa')
    await screen.findByRole('option', { name: /Pytorch MLP/i })
    await user.selectOptions(screen.getByLabelText('ALGORITHM'), 'pytorch_mlp')
    await user.click(screen.getByRole('button', { name: /train model/i }))
    expect(await screen.findByText('Training completed and experiment saved.')).toBeInTheDocument()
    const post = calls.find(c => c.init?.method === 'POST')!
    expect(JSON.parse(String(post.init!.body))).toMatchObject({ dataset: 1, target_column: 'species', algorithm: 'pytorch_mlp' })
    expect(screen.getByText('0.933')).toBeInTheDocument()
  })

  it('shows an error banner when the backend is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('Failed to fetch')))
    render(<App />)
    await waitFor(() => expect(screen.getByText(/Failed to fetch/)).toBeInTheDocument())
  })
})
