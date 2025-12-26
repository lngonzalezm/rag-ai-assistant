# Etapa 1: build de React
FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

# VITE_API_URL se puede inyectar como build-arg
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=${VITE_API_URL}

RUN npm run build

# Etapa 2: Nginx para servir estático
FROM nginx:alpine

# Copiamos build
COPY --from=build /app/dist /usr/share/nginx/html

# Config básica de Nginx (opcional extra)
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
