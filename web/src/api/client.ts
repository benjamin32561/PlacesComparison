/**
 * The one HTTP client for `/api/*`. A failed response always becomes an `ApiError`.
 */

/** A response whose status was not 2xx, or a request that never reached the server. */
export class ApiError extends Error {
  readonly status: number;

  /**
   * Wrap one failed request.
   *
   * @param status - HTTP status, or 0 when the server could not be reached.
   * @param message - What went wrong.
   */
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

/**
 * GET a JSON resource from the API.
 *
 * @param path - Path under the site root, such as `/api/meta`.
 * @param signal - Aborts the request.
 * @returns The parsed body.
 * @throws ApiError with status 0 when the API is unreachable, or the HTTP status with the server's detail.
 */
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, { signal, headers: { Accept: "application/json" } });
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new ApiError(0, "The API is not reachable.");
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = (await res.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      /* body was not JSON */
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}
