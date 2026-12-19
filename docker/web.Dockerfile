# The Places web app. dev: Vite with hot reload; prod: the built app served by vite preview. Both proxy /api.
FROM node:22-bookworm AS dev

WORKDIR /app
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web ./
ENV VITE_HOST=0.0.0.0
EXPOSE 5180
CMD ["npx", "vite"]

FROM dev AS prod
RUN npm run build
CMD ["npx", "vite", "preview"]
