import React from 'react';
import ChatWidget from '../components/ChatWidget';

// This component wraps the entire Docusaurus site
// and adds our chatbot to every page
export default function Root({children}) {
  return (
    <>
      {children}
      <ChatWidget />
    </>
  );
}