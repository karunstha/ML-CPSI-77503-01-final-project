import { render, screen } from '@testing-library/react';
import App from './App';

test('renders app heading', () => {
  render(<App />);
  const heading = screen.getByText(/video frame api demo/i);
  expect(heading).toBeInTheDocument();
});
