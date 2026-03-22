import { useState, useEffect } from 'react';

function useLocalStorage(key, initialValue) {
  // Get from local storage then
  // parse stored json or return initialValue
  const readValue = () => {
    if (typeof window === 'undefined') {
      return initialValue;
    }

    try {
      const item = window.localStorage.getItem(key);
      if (!item) {
        return initialValue;
      }
      let parsed = JSON.parse(item);

      // Add validation specifically for chatbot messages
      if (key === 'chatbot_messages' && Array.isArray(parsed)) {
        parsed = parsed.map(msg => {
          // Ensure timestamp exists and is a valid Date object
          const timestamp = msg.timestamp ? new Date(msg.timestamp) : new Date(); // Default to now if missing
          // Check if the date is valid after parsing/creation
          if (isNaN(timestamp.getTime())) {
            console.warn('Found invalid timestamp in stored message, resetting to now:', msg);
            return { ...msg, timestamp: new Date() }; // Reset to now if invalid
          }
          return { ...msg, timestamp }; // Return message with valid Date object
        });
      }
      // Add similar checks here for other keys like 'user_preferences' if needed

      return parsed;
    } catch (error) {
      console.warn(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  };

  // State to store our value
  // Pass initial state function to useState so logic is only executed once
  const [storedValue, setStoredValue] = useState(readValue);

  // Return a wrapped version of useState's setter function that ...
  // ... persists the new value to localStorage.
  const setValue = (value) => {
    if (typeof window === 'undefined') {
      console.warn('localStorage is not available in this environment');
      return;
    }

    try {
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
      setStoredValue(valueToStore);
    } catch (error) {
      console.warn(`Error setting localStorage key "${key}":`, error);
    }
  };

  return [storedValue, setValue];
}

export default useLocalStorage;