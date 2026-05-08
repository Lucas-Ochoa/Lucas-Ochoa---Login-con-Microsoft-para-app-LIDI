import { NextResponse } from "next/server";
import { getToken } from "next-auth/jwt";
import type { NextRequest } from "next/server";

export async function GET(req: NextRequest) {

  const secret = process.env.AUTH_SECRET;
  const backendUrl = process.env.BACKEND_URL;

  if (!secret) {
    return NextResponse.json({ error: "Configuración inválida" }, { status: 500 });
  }
   // debe coincidir exactamente con auth.ts
  const cookieName = "authjs.session-token";

  const rawJwt = await getToken({
    req,
    secret,
    raw: true,
    cookieName,
  });

  if (!rawJwt) {
    return NextResponse.json({ error: "No autenticado" }, { status: 401 });
  }

  try {
    const res = await fetch(`${backendUrl}/get-all-threads`, {
      headers: {
        "Authorization": `Bearer ${rawJwt}`,
      },
    });

    const data = await res.json();

    return NextResponse.json(data, { status: res.status });

  } catch {

    return NextResponse.json(
      { error: "No se pudo conectar con el servidor del backend. Intente más tarde o contáctese con el soporte técnico." },
      { status: 503 }
    );
  }
}
