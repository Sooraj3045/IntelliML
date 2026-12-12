import { afterEach, describe, expect, it, vi } from 'vitest'
import { getAlgorithms, getDatasets, trainExperiment, uploadDataset } from './api'

function mockFetch(body: unknown, ok = true) {
  const fn = vi.fn().mockResolvedValue({ ok, json: async () => body })
  vi.stubGlobal('fetch', fn)
  return fn
}
afterEach(() => vi.unstubAllGlobals())

describe('api client', () => {
  it('returns parsed JSON for successful requests', async () => {
    const fetchMock = mockFetch([{ id: 1, name: 'a.csv' }])
    expect(await getDatasets()).toEqual([{ id: 1, name: 'a.csv' }])
    expect(String(fetchMock.mock.calls[0][0])).toMatch(/\/datasets\/$/)
  })

  it('throws the server error message for failed requests', async () => {
    mockFetch({ error: 'Maximum file size is 10 MB.' }, false)
    await expect(getDatasets()).rejects.toThrow('Maximum file size is 10 MB.')
  })

  it('falls back to a generic message when no error is provided', async () => {
    mockFetch({}, false)
    await expect(getDatasets()).rejects.toThrow('Request failed')
  })

  it('uploads the file as multipart form data', async () => {
    const fetchMock = mockFetch({ id: 2 })
    await uploadDataset(new File(['a,b\n1,2'], 'x.csv', { type: 'text/csv' }))
    const [, options] = fetchMock.mock.calls[0]
    expect(options.method).toBe('POST')
    expect(options.body).toBeInstanceOf(FormData)
    expect((options.body as FormData).get('file')).toBeInstanceOf(File)
  })

  it('posts the training request as JSON', async () => {
    const fetchMock = mockFetch({ id: 3 })
    await trainExperiment({ dataset: 1, target_column: 'y', task: 'classification', algorithm: 'pytorch_mlp' })
    const [url, options] = fetchMock.mock.calls[0]
    expect(String(url)).toMatch(/\/experiments\/$/)
    expect(JSON.parse(options.body)).toMatchObject({ algorithm: 'pytorch_mlp', target_column: 'y' })
  })

  it('loads the algorithm catalogue', async () => {
    mockFetch({ classification: [], regression: [] })
    expect(await getAlgorithms()).toEqual({ classification: [], regression: [] })
  })
})
