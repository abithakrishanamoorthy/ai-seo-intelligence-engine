FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.27-alpine
RUN apk add --no-cache apache2-utils
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --chmod=755 auth.sh /docker-entrypoint.d/40-auth.sh
COPY --from=build /app/dist /usr/share/nginx/html
