export type User = { user_id: number; name: string | null; role: 'customer' | 'administrator' }

export type Screening = {
  screening_id: number
  movie_id: number
  title: string
  description: string
  genres: string[]
  starts_at: string
  theater_id: number
  screening_language: string
  supports_3d: boolean
  enhanced_sound: boolean
  available_seats: number
  unit_price: string
  sales_open: boolean
}

export type Results = { screenings: Screening[]; genres: string[]; languages: string[] }

export type Payment = {
  id: number
  payment_type: 'credit_card' | 'debit_card'
  masked_number: string
  active: boolean
}

export type Receipt = {
  purchase_id: number
  ticket_quantity: number
  unit_price: string
  total_amount: string
}

export type Purchase = Pick<Screening, 'title' | 'starts_at' | 'theater_id' | 'screening_language'>
  & Omit<Receipt, 'unit_price'>

export type ScheduleRow = Pick<Screening, 'screening_id' | 'theater_id' | 'title' | 'starts_at' | 'available_seats'> & {
  language: string
  ends_at: string
  capacity: number
  tickets_sold: number
}

export type Options = {
  movies: {
    id: number
    title: string
    minutes: number
    languages: { id: number; name: string; original: boolean }[]
  }[]
  theaters: { id: number; capacity: number; supports_3d: boolean; enhanced_sound: boolean }[]
}

export type Revenue = { title: string; tickets_sold: number; revenue: string }

export type Occupancy = {
  movie_id: number
  title: string
  screening_count: number
  tickets_sold: number
  total_capacity: number
  occupancy_percent: string
}
