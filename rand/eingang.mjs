// Worker vor den statischen Dateien in ./site. Er läuft nur für die Startseite "/" (siehe wrangler.jsonc, run_worker_first)
// und wählt dort die Sprache nach dem Browser: Deutsch bleibt auf "/", alle anderen kommen nach "/en/".
import { eingang } from "./sprachwahl.mjs";

export const PFADE = { de: "/", en: "/en/" };

export default {
  fetch: (request, env) => eingang(request, (r) => env.ASSETS.fetch(r), PFADE),
};
