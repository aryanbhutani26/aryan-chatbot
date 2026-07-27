#!/bin/bash
# Demo script for Task 9: Chat API & Full Endpoint Suite

echo "1. Checking Health"
curl -s http://localhost:8000/api/v1/health | jq

echo -e "\n2. Starting a Chat Conversation"
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"user_message": "Hello, how are you today?"}')
echo $RESPONSE | jq

CONV_ID=$(echo $RESPONSE | jq -r '.conversation_id')

echo -e "\n3. Sending a Follow-up Message"
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d "{\"user_message\": \"What did Papa like to eat?\", \"conversation_id\": \"$CONV_ID\"}" | jq

echo -e "\n4. Listing Conversations"
curl -s http://localhost:8000/api/v1/conversations | jq

echo -e "\n5. Fetching Specific Conversation"
curl -s http://localhost:8000/api/v1/conversations/$CONV_ID | jq

echo -e "\n6. Searching Memories"
curl -s "http://localhost:8000/api/v1/memories/search?q=food" | jq

echo -e "\n7. Listing Reflections"
curl -s http://localhost:8000/api/v1/reflections | jq
