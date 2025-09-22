import { create } from "zustand";

export const useAlertStore = create((set) => ({
  alert: null, // { type: "success"|"danger"|"warning"|"info", message: "" }
  showAlert: (type, message, duration = 4000) => {
    set({ alert: { type, message } });
    // Auto-hide after `duration` ms
    setTimeout(() => set({ alert: null }), duration);
  },
  hideAlert: () => set({ alert: null }),
}));
