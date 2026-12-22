// @ts-check
import { defineConfig } from 'astro/config';
import wix from "@wix/astro";
import wixPages from "@wix/astro-pages";

import react from "@astrojs/react";
import wixHostingAdapter from "@wix/astro-wix-hosting-adapter";

// https://astro.build/config
export default defineConfig({
  integrations: [wix(), wixPages(), react()],
  security: { checkOrigin: false },
  adapter: wixHostingAdapter(),

  image: {
    domains: ["static.wixstatic.com"],
  },

  output: "server",

  // Addresses from the old website
  redirects: {
    "/gardening": { status: 301, destination: "/turfing-garden" },
    "/gallery": { status: 301, destination: "/driveways" },
    "/before-afters": { status: 301, destination: "/driveways" },
    "/information": { status: 301, destination: "/contact" },
  },
});