// store/persistStore.js
import { persist } from "zustand/middleware";

export const withSessionPersist = (config, storeName) =>
  persist(config, {
    name: storeName,
    storage: {
      getItem: (name) => sessionStorage.getItem(name),
      setItem: (name, value) => sessionStorage.setItem(name, value),
      removeItem: (name) => sessionStorage.removeItem(name),
    },
  });
