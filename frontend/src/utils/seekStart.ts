export function seekStart(
    flagSeconds: number,
    leadSeconds: number,
    duration: number
) : number {
    const safeDuration = Math.max(0,duration)
    const rawTarget = flagSeconds - leadSeconds
    return Math.min(Math.max(0, rawTarget), safeDuration)
}