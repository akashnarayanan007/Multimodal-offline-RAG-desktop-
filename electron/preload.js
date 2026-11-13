const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  getFastApiPort: () => ipcRenderer.invoke('get-fastapi-port'),
  openEvidence: (source) => ipcRenderer.invoke('open-evidence', source)
});
