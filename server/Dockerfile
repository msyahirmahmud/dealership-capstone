FROM node:24-bookworm-slim

WORKDIR /app

# Copy package.json and install dependencies
COPY package*.json ./
RUN npm ci --omit=dev

# Copy the rest of the application
COPY . .

# Expose the port the Express app runs on
EXPOSE 3030

# Start the application
USER node

CMD [ "node", "index.js" ]
