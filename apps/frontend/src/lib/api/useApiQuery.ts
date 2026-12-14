import { useEffect, useState } from 'react'
import { ApiError } from './client'

interface FetchState<T> {
  data: T | null
  error: ApiError | Error | null
  isLoading: boolean
}

/**
 * Minimal hook for GETs: runs `fetcher` when `deps` change and exposes
 * data/error/isLoading. For mutations, call apiFetch directly.
 */
export function useApiQuery<T>(fetcher: () => Promise<T>, deps: unknown[]): FetchState<T> {
  const [state, setState] = useState<FetchState<T>>({
    data: null,
    error: null,
    isLoading: true,
  })

  useEffect(() => {
    let cancelled = false
    setState((prev) => ({ ...prev, isLoading: true, error: null }))

    fetcher()
      .then((data) => {
        if (!cancelled) setState({ data, error: null, isLoading: false })
      })
      .catch((error: ApiError | Error) => {
        if (!cancelled) setState({ data: null, error, isLoading: false })
      })

    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return state
}
