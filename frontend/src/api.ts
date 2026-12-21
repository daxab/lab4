export type Level = "public" | "internal" | "confidential" | "secret";
export type Session = { login: string; token: string; clearance: Level };
export type Resource = { id: number; title: string; classification: Level; allowed: boolean };
export type Document = Resource & { content: string };

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export async function api<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body) headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  let response: Response;
  try {
    response = await fetch(`/api${path}`, { ...options, headers });
  } catch {
    throw new Error("Сервер недоступен. Проверьте подключение и повторите попытку.");
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? detail.map(({ message }) => message).join(" ")
      : detail;
    throw new ApiError(response.status, message || "Сервер не смог обработать запрос.");
  }
  return data as T;
}

export const levels: Level[] = ["public", "internal", "confidential", "secret"];
export const levelLabels: Record<Level, string> = {
  public: "Открытый",
  internal: "Внутренний",
  confidential: "Конфиденциальный",
  secret: "Секретный",
};
