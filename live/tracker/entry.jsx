import { createRoot } from "react-dom/client";
import FitnessTracker from "./app.jsx";
window.__mountTracker = (el) => createRoot(el).render(<FitnessTracker />);
