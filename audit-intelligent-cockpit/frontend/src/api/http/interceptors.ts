export const attachAuth = (headers: Headers, token?: string) => {
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
}
