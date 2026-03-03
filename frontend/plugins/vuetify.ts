// Vuetify plugin for NuxtJS
import { createVuetify } from "vuetify";
import * as components from "vuetify/components";
import * as directives from "vuetify/directives";

export default defineNuxtPlugin((app) => {
    const vuetify = createVuetify({
        components,
        directives,
        theme: {
            defaultTheme: "dark",
            themes: {
                dark: {
                    dark: true,
                    colors: {
                        background: "#0f172a",
                        surface: "#1e293b",
                        "surface-variant": "#263245",
                        primary: "#3b82f6",
                        "primary-darken-1": "#2563eb",
                        secondary: "#8b5cf6",
                        success: "#10b981",
                        warning: "#f59e0b",
                        error: "#ef4444",
                        info: "#06b6d4",
                        "on-background": "#e2e8f0",
                        "on-surface": "#e2e8f0",
                    },
                },
            },
        },
        defaults: {
            VCard: { rounded: "lg" },
            VBtn: { rounded: "lg" },
            VTextField: { variant: "outlined", density: "comfortable" },
            VTextarea: { variant: "outlined", density: "comfortable" },
            VSelect: { variant: "outlined", density: "comfortable" },
            VChip: { rounded: "lg" },
        },
    });
    app.vueApp.use(vuetify);
});
