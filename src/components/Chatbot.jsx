import React, { useState } from 'react';
import { Card } from './ui/Card';
import { Input } from './ui/Input';
import { Button } from './ui/Button';
import { motion } from 'framer-motion';
import { CardContent } from './ui/Card';

const Chatbot = () => {
  const [messages, setMessages] = useState([
    { sender: 'bot', text: 'Hello! How can I assist you today?' },
  ]);
  const [input, setInput] = useState('');

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMessage = { sender: 'user', text: input };
    setMessages([...messages, userMessage]);

    try {
      const response = await fetch('http://127.0.0.1:5000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: input }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      const botMessage = { sender: 'bot', text: data.reply };
      setMessages([...messages, userMessage, botMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        sender: 'bot',
        text: 'Failed to connect to the server. Please try again.',
      };
      setMessages([...messages, userMessage, errorMessage]);
    }

    setInput('');
  };

  return (
    <Card className="w-full max-w-lg mx-auto mt-5 p-5 shadow-lg border border-gray-200 rounded-2xl bg-gray-50">
      <CardContent className="flex flex-col space-y-4">
        <motion.div
          className="chat-box p-3 overflow-y-auto max-h-96 border border-gray-300 rounded-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          {messages.map((msg, index) => (
            <motion.div
              key={index}
              className={`p-2 my-1 rounded-lg text-sm ${
                msg.sender === 'user' ? 'bg-blue-200 text-right ml-auto' : 'bg-green-200 text-left mr-auto'
              }`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3 }}
            >
              {msg.text}
            </motion.div>
          ))}
        </motion.div>

        <div className="flex space-x-2">
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            className="flex-1"
          />
          <Button
            onClick={handleSend}
            className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-xl"
          >
            Send
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default Chatbot;
