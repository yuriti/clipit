// How the person signed in to StreamMoment, in words. `t` is the window's translator.
const PROVIDERS = ["google", "twitch", "telegram", "tiktok", "test"];

// «Signed in with Google», or "" for a provider the window does not know.
export const signedInWith = (who, t) => (PROVIDERS.includes(who?.provider) ? t("sm_with", { via: t("sm_via_" + who.provider) }) : "");

// «Signed in with Google · <name>»; an unknown provider leaves just the name.
export const signInLabel = (who, t) => [signedInWith(who, t), who?.name].filter(Boolean).join(" · ") || t("sm_account");
