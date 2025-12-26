// API Configuration
// Uses environment variable in production, falls back to localhost in development
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001';

export const API_ENDPOINTS = {
  base: API_BASE_URL,
  transcribeAudio: `${API_BASE_URL}/api/transcribe-audio`,
  getDoctorResponse: `${API_BASE_URL}/api/get-doctor-response`,
  audioStatus: (filename) => `${API_BASE_URL}/api/audio-status/${filename}`,
  searchDoctors: `${API_BASE_URL}/api/search-doctors`,
  searchDoctorsByCity: `${API_BASE_URL}/api/search-doctors-by-city`,
  emergencyClassify: `${API_BASE_URL}/api/emergency/classify`,
  emergencyHospitals: `${API_BASE_URL}/api/emergency/hospitals`,
  health: `${API_BASE_URL}/api`,
};

export const getAudioUrl = (audioPath) => {
  if (audioPath.startsWith('http')) {
    return audioPath;
  }
  return `${API_BASE_URL}${audioPath}`;
};
