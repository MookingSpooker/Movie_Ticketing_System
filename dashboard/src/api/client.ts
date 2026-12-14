import axios from 'axios'

export const api = axios.create({ baseURL: '/api', timeout: 10_000 })

export function message(error: unknown) {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (error.code === 'ECONNABORTED') return 'Request timed out. Check the latest records before trying again.'
  }
  return 'Could not reach the cinema. Check both local servers and try again.'
}
