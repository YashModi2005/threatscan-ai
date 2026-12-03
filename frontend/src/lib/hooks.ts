import { useCallback, useEffect, useRef, useState, type DependencyList } from 'react';
import { errorMessage } from './ui';

/** Runs `fetcher` whenever `deps` change; ignores responses from superseded calls. */
export function useApi<T>(fetcher: () => Promise<T>, deps: DependencyList, fallbackError = 'Request failed') {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  useEffect(() => {
    let live = true;
    setLoading(true);
    setError(null);
    fetcherRef.current()
      .then((d) => { if (live) setData(d); })
      .catch((err) => { if (live) setError(errorMessage(err, fallbackError)); })
      .finally(() => { if (live) setLoading(false); });
    return () => { live = false; };
    // deps are supplied by the caller
  }, [...deps, tick, fallbackError]); // eslint-disable-line react-hooks/exhaustive-deps

  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { data, loading, error, reload };
}

export function useDebounced<T>(value: T, ms = 300): T {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return v;
}
