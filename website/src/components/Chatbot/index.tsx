import React, { useState, useEffect, useRef } from 'react';
import { useColorMode } from '@docusaurus/theme-common';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import BrowserOnly from '@docusaurus/BrowserOnly';

import styles from './Chatbot.module.css';

const Chatbot = ({ initialContext = "" }) => {
  const [messages, setMessages] = useState([
    { id: 1, role: 'assistant', content: 'Hello! I\'m your Physical AI & Humanoid Robotics assistant. How can I help you with the book content today?' }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedText, setSelectedText] = useState(initialContext);
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const { colorMode } = useColorMode();
  const isDarkMode = colorMode === 'dark';

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1/rag';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Function to get selected text from the page
  useEffect(() => {
    const handleSelection = () => {
      const selectedText = window.getSelection().toString().trim();
      if (selectedText) {
        setSelectedText(selectedText);
      }
    };

    document.addEventListener('mouseup', handleSelection);
    return () => {
      document.removeEventListener('mouseup', handleSelection);
    };
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage = { id: Date.now(), role: 'user', content: inputValue };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Add selected text as context if available
      const requestBody = {
        messages: [
          ...messages.map(msg => ({ role: msg.role, content: msg.content })),
          { role: 'user', content: inputValue }
        ],
        context_text: selectedText || undefined,
        max_tokens: 500,
        temperature: 0.7
      };

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      const botMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.response,
        sources: data.sources
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const clearChat = () => {
    setMessages([
      { id: 1, role: 'assistant', content: 'Hello! I\'m your Physical AI & Humanoid Robotics assistant. How can I help you with the book content today?' }
    ]);
    setSelectedText("");
  };

  return (
    <div className={`${styles.chatbotContainer} ${isDarkMode ? styles.dark : styles.light}`}>
      <div className={styles.chatHeader}>
        <h3>Physical AI & Humanoid Robotics Assistant</h3>
        <button onClick={clearChat} className={styles.clearButton}>
          Clear Chat
        </button>
      </div>

      {selectedText && (
        <div className={styles.selectedTextPreview}>
          <strong>Selected Text Context:</strong>
          <p>"{selectedText.substring(0, 100)}{selectedText.length > 100 ? '...' : ''}"</p>
        </div>
      )}

      <div className={styles.messagesContainer}>
        {messages.map((message) => (
          <div
            key={message.id}
            className={`${styles.message} ${
              message.role === 'user' ? styles.userMessage : styles.assistantMessage
            }`}
          >
            <div className={styles.messageContent}>
              {message.content}
              {message.sources && message.sources.length > 0 && (
                <details className={styles.sources}>
                  <summary>Sources</summary>
                  <ul>
                    {message.sources.map((source, idx) => (
                      <li key={idx}>
                        <strong>{source.title || 'Source'}</strong>
                        {source.score && <span> (Relevance: {(source.score * 100).toFixed(1)}%)</span>}
                      </li>
                    ))}
                  </ul>
                </details>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className={styles.message + ' ' + styles.assistantMessage}>
            <div className={styles.messageContent}>
              <div className={styles.typingIndicator}>
                <div></div>
                <div></div>
                <div></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className={styles.inputForm}>
        <textarea
          ref={textareaRef}
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about Physical AI, ROS 2, Gazebo, NVIDIA Isaac, VLA systems..."
          className={styles.textInput}
          rows="2"
          disabled={isLoading}
        />
        <button
          type="submit"
          className={styles.sendButton}
          disabled={!inputValue.trim() || isLoading}
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </form>
    </div>
  );
};

const ChatbotWrapper = (props) => {
  return (
    <BrowserOnly>
      {() => <Chatbot {...props} />}
    </BrowserOnly>
  );
};

export default ChatbotWrapper;