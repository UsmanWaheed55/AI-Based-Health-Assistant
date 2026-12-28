'use client';

import { useState, useEffect, useRef } from 'react';

interface VoiceInputProps {
  onTranscript: (text: string) => void;
  language: 'en' | 'ur';
}

// Extend Window interface for webkit support
declare global {
  interface Window {
    webkitSpeechRecognition: any;
    SpeechRecognition: any;
  }
}

export default function VoiceInput({ onTranscript, language }: VoiceInputProps) {
  const [isListening, setIsListening] = useState(false);
  const [isSupported, setIsSupported] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const recognitionRef = useRef<any>(null);

  const isUrdu = language === 'ur';

  useEffect(() => {
    // Check if speech recognition is supported
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      setIsSupported(false);
      return;
    }

    // Initialize speech recognition
    const recognition = new SpeechRecognition();
    recognition.continuous = false; // Stop after one phrase
    recognition.interimResults = false; // Only return final results
    recognition.maxAlternatives = 1;

    // Set language based on current UI language
    recognition.lang = language === 'ur' ? 'ur-PK' : 'en-PK';

    recognition.onstart = () => {
      setIsListening(true);
      setError(null);
    };

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      onTranscript(transcript);
      setIsListening(false);
    };

    recognition.onerror = (event: any) => {
      console.error('Speech recognition error:', event.error);
      setIsListening(false);
      
      switch (event.error) {
        case 'no-speech':
          setError(isUrdu ? 'کوئی آواز نہیں سنی گئی' : 'No speech detected');
          break;
        case 'audio-capture':
          setError(isUrdu ? 'مائیکروفون تک رسائی نہیں' : 'No microphone access');
          break;
        case 'not-allowed':
          setError(isUrdu ? 'مائیکروفون کی اجازت مسترد' : 'Microphone permission denied');
          break;
        case 'network':
          setError(isUrdu ? 'نیٹ ورک کی خرابی' : 'Network error');
          break;
        default:
          setError(isUrdu ? 'آواز کی پہچان ناکام' : 'Voice recognition failed');
      }

      // Clear error after 3 seconds
      setTimeout(() => setError(null), 3000);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
    };
  }, [language, isUrdu, onTranscript]);

  const startListening = () => {
    if (!isSupported) {
      setError(isUrdu 
        ? 'آواز سپورٹ نہیں ہے - Chrome استعمال کریں'
        : 'Voice not supported - Use Chrome browser');
      setTimeout(() => setError(null), 3000);
      return;
    }

    setError(null);
    
    try {
      if (recognitionRef.current) {
        recognitionRef.current.start();
      }
    } catch (err) {
      console.error('Failed to start recognition:', err);
      setError(isUrdu ? 'شروع نہیں ہو سکا' : 'Failed to start');
      setTimeout(() => setError(null), 3000);
    }
  };

  const stopListening = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
    setIsListening(false);
  };

  if (!isSupported) {
    return (
      <button
        type="button"
        disabled
        className="p-2 text-[#94A3B8] cursor-not-allowed"
        title={isUrdu ? 'آواز سپورٹ نہیں ہے' : 'Voice not supported'}
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
          <line x1="4" y1="4" x2="20" y2="20" stroke="currentColor" strokeWidth={2} />
        </svg>
      </button>
    );
  }

  return (
    <div className="relative">
      {isListening ? (
        <button
          type="button"
          onClick={stopListening}
          className="p-2 text-[#DC2626] hover:bg-[#FEF2F2] rounded-lg transition-all animate-pulse"
          title={isUrdu ? 'رک جائیں' : 'Stop listening'}
        >
          <div className="relative">
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="8" />
            </svg>
            <div className="absolute -top-1 -right-1 w-2 h-2 bg-[#DC2626] rounded-full animate-ping" />
          </div>
        </button>
      ) : (
        <button
          type="button"
          onClick={startListening}
          className="p-2 text-[#0D9488] hover:bg-[#F0FDFA] rounded-lg transition-all"
          title={isUrdu ? 'آواز سے تلاش کریں' : 'Voice search'}
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
          </svg>
        </button>
      )}

      {/* Listening indicator */}
      {isListening && (
        <div className="absolute -bottom-8 left-1/2 -translate-x-1/2 whitespace-nowrap">
          <div className="bg-[#DC2626] text-white text-[11px] font-semibold px-2 py-1 rounded-full shadow-lg flex items-center gap-1">
            <div className="w-1.5 h-1.5 bg-white rounded-full animate-pulse" />
            {isUrdu ? 'سن رہا ہوں...' : 'Listening...'}
          </div>
        </div>
      )}

      {/* Error message */}
      {error && (
        <div className="absolute -bottom-8 left-1/2 -translate-x-1/2 whitespace-nowrap">
          <div className="bg-[#FEF2F2] text-[#DC2626] text-[11px] font-medium px-2 py-1 rounded border border-[#FEE2E2] shadow-sm">
            {error}
          </div>
        </div>
      )}
    </div>
  );
}
