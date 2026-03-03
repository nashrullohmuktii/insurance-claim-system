// https://nuxt.com/docs/api/configuration/nuxt-config
import vuetify, { transformAssetUrls } from "vite-plugin-vuetify";

export default defineNuxtConfig({
    compatibilityDate: "2024-11-01",
    devtools: { enabled: true },

    typescript: {
        strict: true,
        typeCheck: false,
    },

    modules: [
        "@nuxtjs/tailwindcss",
        "@pinia/nuxt",
        (_options, nuxt) => {
            nuxt.hooks.hook("vite:extendConfig", (config) => {
                // eslint-disable-next-line @typescript-eslint/ban-ts-comment
                // @ts-expect-error
                config.plugins.push(vuetify({ autoImport: true }));
            });
        },
    ],

    vite: {
        vue: {
            template: {
                transformAssetUrls,
            },
        },
    },

    build: {
        transpile: ["vuetify"],
    },

    css: ["~/assets/css/main.css", "@mdi/font/css/materialdesignicons.css"],

    runtimeConfig: {
        apiBase: process.env.NUXT_API_BASE || process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000",
        public: {
            apiBase: process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000",
        },
    },

    app: {
        head: {
            title: "Insurance Claim System",
            meta: [
                { charset: "utf-8" },
                { name: "viewport", content: "width=device-width, initial-scale=1" },
                {
                    name: "description",
                    content: "Insurance Claim Approval System — Manage and process insurance claims efficiently.",
                },
            ],
            link: [
                {
                    rel: "preconnect",
                    href: "https://fonts.googleapis.com",
                },
                {
                    rel: "stylesheet",
                    href: "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap",
                },
            ],
        },
    },
});
