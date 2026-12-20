// The Stakka & Skynet mix's data for the figures (src/lib/mix-data.ts).
import type { APIRoute } from "astro";
import { jsonResponse } from "../../lib/docs.ts";
import { mixData } from "../../lib/mix-data.ts";

export const GET: APIRoute = () => jsonResponse(mixData());
