import NextAuth from "next-auth";
import GoogleProvider from "next-auth/providers/google";
import MicrosoftEntraID from "next-auth/providers/microsoft-entra-id"; // <- nuevo import
import jwt from "jsonwebtoken";
import { JWT } from "next-auth/jwt";

export const { auth, handlers, signIn, signOut } = NextAuth({
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
    MicrosoftEntraID({                                                  // <- cambiar proveedor
      clientId: process.env.AZURE_AD_CLIENT_ID!,
      clientSecret: process.env.AZURE_AD_CLIENT_SECRET!,
      issuer: `https://login.microsoftonline.com/${process.env.AZURE_AD_TENANT_ID}/v2.0`,
    }),
  ],
  session: {
    strategy: "jwt",
    maxAge: 3 * 24 * 60 * 60,
  },
  secret: process.env.AUTH_SECRET,

  cookies: {
    sessionToken: {
      name: "authjs.session-token", // <- Nuevo nombre de cookie para evitar conflictos
      options: {
        httpOnly: true,
        sameSite: "lax",
        path: "/",
        secure: false,
      },
    },
  },

  jwt: {
    maxAge: 3 * 24 * 60 * 60,
    encode: async ({ secret, token }) => {
      const payload = {
        ...token,
        iat: Math.floor(Date.now() / 1000),
      };
      return jwt.sign(payload, secret as string, { algorithm: "HS256" });
    },
    decode: async ({ secret, token }) => {
      return jwt.verify(token!, secret as string, {
        algorithms: ["HS256"],
      }) as JWT;
    },
  },

  callbacks: {
    async jwt({ token, account, profile }) {
      if (account && profile) {
        token.provider = account.provider;

        token.email =
          profile.email ||
          (profile as any).preferred_username ||
          (profile as any).upn ||
          null;

        token.name =
          profile.name ||
          (profile as any).displayName ||
          null;

        token.picture =
          (profile as any).picture ??
          (profile as any).image ??
          null;

        token.sub =
          profile.sub ??
          (profile as any).oid ??
          undefined;
      }

      // Log temporal para verificar que el token tiene email
      console.log("JWT TOKEN GENERADO:", {
        email: token.email,
        provider: token.provider,
        sub: token.sub,
      });

      return token;
    },

    async session({ session, token }) {
      if (token) {
        session.user.email = token.email as string;
        session.user.name = token.name as string;
        session.user.image = token.picture as string;
      }
      return session;
    },
  },
});