export function useApi<T>(path: string) {
  return useFetch<T>(`http://localhost:3000${path}`, { key: path })
}
