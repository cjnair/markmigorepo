# Google sign-in deployment setup

Google sign-in is enabled only when both `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are present. Keep the secret in Render environment variables; never commit it to GitHub.

## 1. Create Google OAuth credentials

1. Open the Google Cloud Console and select or create a project.
2. Configure the OAuth consent screen for the MarkMigo application. Use the appropriate audience and complete the required app details.
3. Create an OAuth client ID with application type **Web application**.
4. Add the exact Render portal origin to **Authorized JavaScript origins**:
   `https://markmigo.mindmathz.in`
5. Add this exact URI to **Authorized redirect URIs**:
   `https://markmigo.mindmathz.in/auth/google/callback`
6. Copy the client ID and client secret. Do not share the client secret in chat or commit it to the repository.

If the portal's canonical APP_URL differs, use that exact origin and callback URL instead.

## 2. Configure Render

In the MarkMigo Web Service on Render, open **Environment** and set:

- `APP_ENV=production`
- `APP_URL=https://markmigo.mindmathz.in`
- `GOOGLE_CLIENT_ID=<Google OAuth client ID>`
- `GOOGLE_CLIENT_SECRET=<Google OAuth client secret>`

Keep the existing `DATABASE_URL` unchanged. Do not enable `ENABLE_DEMO_LOGIN` in production. Save the changes only when the OAuth change has been reviewed and the intended deployment is ready.

## 3. Callback and account behaviour

- Google sign-in requests only OpenID, email and basic profile scopes.
- The authorization-code flow uses PKCE and a short-lived, single-use state value.
- Only a Google-verified email address is accepted.
- A verified matching email links to the existing student account, preserving its attempts, grades, bookmarks and access history.
- New Google accounts are created as student accounts with the existing Free access rules.
- Admin and suspended accounts cannot sign in through the student Google flow.
- Google credentials are not stored in the database. The stable Google subject is stored to link future sign-ins.

## 4. Validate before launch

1. Use a test Google account to register and sign in.
2. Sign out and sign in again; confirm the same student account is restored.
3. Check an existing student account with the same verified email; confirm the existing history is visible.
4. Confirm an unverified email and an expired/replayed OAuth state are rejected.
5. Confirm guest attempts made before sign-in are attached to the resulting student account.
6. Confirm the admin login remains unavailable through the student sign-in flow.
7. Check Render logs for startup/migration errors and verify `/health/ready`.

Do not merge or deploy until the pull request checks and these production configuration steps have been reviewed.
