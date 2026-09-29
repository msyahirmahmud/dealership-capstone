FROM node:18.12.1-bullseye-slim

WORKDIR /app

# Copy package.json and install dependencies
COPY package.json .
RUN npm install

# Copy the rest of the application
COPY . .

# Expose the port the Express app runs on
EXPOSE 3030

# Start the application
CMD [ "node", "index.js" ]
