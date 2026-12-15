import React, { useState } from 'react';
import EventListPage from './pages/EventListPage.jsx';
import EventDetailPage from './pages/EventDetailPage.jsx';
import EventCreatePage from './pages/EventCreatePage.jsx';

export default function App() {
  const [view, setView] = useState({ page: 'list', eventId: null });

  const goList = () => setView({ page: 'list', eventId: null });

  if (view.page === 'detail') {
    return <EventDetailPage eventId={view.eventId} onBack={goList} />;
  }
  if (view.page === 'create') {
    return <EventCreatePage onDone={goList} onCancel={goList} />;
  }
  return (
    <EventListPage
      onSelect={(id) => setView({ page: 'detail', eventId: id })}
      onCreate={() => setView({ page: 'create', eventId: null })}
    />
  );
}
