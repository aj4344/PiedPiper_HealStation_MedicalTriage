// 🚑 Ambulance ETA Component - Real-time ambulance tracking and ETA display
import React, { useState, useEffect, useCallback, useRef } from 'react';
import styled, { keyframes } from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FaAmbulance,
  FaPhoneAlt,
  FaMapMarkerAlt,
  FaClock,
  FaRoute,
  FaFirstAid,
  FaCheckCircle,
  FaExclamationTriangle,
  FaShareAlt,
  FaWhatsapp,
  FaTimes,
  FaSync
} from 'react-icons/fa';
import axios from 'axios';
import { API_BASE_URL } from '../../config/api';

// ============ ANIMATIONS ============
const pulse = keyframes`
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
`;

const ambulanceDrive = keyframes`
  0% { transform: translateX(-5px); }
  50% { transform: translateX(5px); }
  100% { transform: translateX(-5px); }
`;

const progressPulse = keyframes`
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
`;

const sirenFlash = keyframes`
  0%, 100% { color: #DC2626; }
  50% { color: #3B82F6; }
`;

// ============ STYLED COMPONENTS ============
const ETAContainer = styled(motion.div)`
  background: linear-gradient(135deg, rgba(30, 30, 35, 0.98), rgba(20, 20, 25, 0.98));
  border: 2px solid ${props => props.$statusColor || '#22C55E'};
  border-radius: 20px;
  padding: 1.5rem;
  margin: 1rem 0;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3),
              0 0 20px ${props => props.$statusColor || '#22C55E'}30;
`;

const ETAHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
`;

const ETATitle = styled.h3`
  color: white;
  font-size: 1.1rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  
  svg {
    animation: ${sirenFlash} 1s ease-in-out infinite;
  }
`;

const StatusBadge = styled.span`
  background: ${props => props.$color || '#22C55E'}30;
  color: ${props => props.$color || '#22C55E'};
  padding: 0.35rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const ETADisplay = styled.div`
  text-align: center;
  padding: 1.5rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
`;

const ETATime = styled.div`
  font-size: 3rem;
  font-weight: 700;
  color: white;
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: 0.5rem;
  
  .unit {
    font-size: 1.2rem;
    color: rgba(255, 255, 255, 0.7);
    font-weight: 400;
  }
`;

const ETASubtext = styled.p`
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.95rem;
  margin: 0.5rem 0 0;
`;

const AmbulanceIcon = styled.div`
  font-size: 2.5rem;
  color: ${props => props.$color || '#22C55E'};
  animation: ${ambulanceDrive} 2s ease-in-out infinite;
  margin-bottom: 0.5rem;
`;

const ProgressSection = styled.div`
  padding: 1rem 0;
`;

const ProgressBar = styled.div`
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
  margin: 0.5rem 0;
`;

const ProgressFill = styled.div`
  height: 100%;
  background: linear-gradient(90deg, #22C55E, #4ADE80);
  border-radius: 4px;
  width: ${props => props.$progress || 0}%;
  transition: width 1s ease-out;
  animation: ${progressPulse} 2s ease-in-out infinite;
`;

const ProgressLabels = styled.div`
  display: flex;
  justify-content: space-between;
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.75rem;
  margin-top: 0.5rem;
`;

const InfoGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  padding: 1rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
`;

const InfoCard = styled.div`
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 0.75rem;
  text-align: center;
  
  .icon {
    font-size: 1.2rem;
    color: ${props => props.$iconColor || '#3B82F6'};
    margin-bottom: 0.35rem;
  }
  
  .label {
    color: rgba(255, 255, 255, 0.5);
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  
  .value {
    color: white;
    font-size: 0.95rem;
    font-weight: 600;
    margin-top: 0.25rem;
  }
`;

const DriverInfo = styled.div`
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  margin: 1rem 0;
`;

const DriverAvatar = styled.div`
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #3B82F6, #1D4ED8);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.2rem;
  font-weight: 600;
`;

const DriverDetails = styled.div`
  flex: 1;
  
  .name {
    color: white;
    font-weight: 600;
    font-size: 1rem;
  }
  
  .type {
    color: rgba(255, 255, 255, 0.6);
    font-size: 0.85rem;
  }
`;

const CallDriverButton = styled.a`
  background: #22C55E;
  color: white;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
  transition: all 0.3s ease;
  
  &:hover {
    background: #16A34A;
    transform: scale(1.1);
  }
`;

const FirstAidSection = styled.div`
  background: linear-gradient(135deg, rgba(234, 88, 12, 0.15), rgba(220, 38, 38, 0.1));
  border: 1px solid rgba(234, 88, 12, 0.3);
  border-radius: 12px;
  padding: 1rem;
  margin: 1rem 0;
`;

const FirstAidTitle = styled.h4`
  color: #F97316;
  font-size: 0.9rem;
  font-weight: 600;
  margin: 0 0 0.75rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const FirstAidList = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
  
  li {
    color: rgba(255, 255, 255, 0.85);
    font-size: 0.85rem;
    padding: 0.4rem 0;
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
    line-height: 1.4;
    
    &::before {
      content: '•';
      color: #F97316;
      font-size: 1.2rem;
      line-height: 1;
    }
  }
`;

const ActionButtons = styled.div`
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
  margin-top: 1rem;
`;

const ActionButton = styled.button`
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.75rem;
  background: ${props => props.$bgColor || 'rgba(255, 255, 255, 0.1)'};
  color: ${props => props.$color || 'white'};
  border: 1px solid ${props => props.$borderColor || 'rgba(255, 255, 255, 0.2)'};
  border-radius: 10px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
  
  &:hover {
    background: ${props => props.$hoverBg || 'rgba(255, 255, 255, 0.15)'};
    transform: translateY(-2px);
  }
  
  svg {
    font-size: 1rem;
  }
`;

const EmergencyBackup = styled.div`
  text-align: center;
  padding: 1rem;
  background: rgba(220, 38, 38, 0.1);
  border: 1px solid rgba(220, 38, 38, 0.3);
  border-radius: 10px;
  margin-top: 1rem;
  
  .message {
    color: rgba(255, 255, 255, 0.8);
    font-size: 0.85rem;
    margin-bottom: 0.5rem;
  }
  
  a {
    color: #EF4444;
    font-weight: 600;
    text-decoration: none;
    font-size: 1.1rem;
    
    &:hover {
      text-decoration: underline;
    }
  }
`;

const LoadingState = styled.div`
  text-align: center;
  padding: 2rem;
  color: white;
  
  .spinner {
    width: 40px;
    height: 40px;
    border: 3px solid rgba(255, 255, 255, 0.1);
    border-top-color: #22C55E;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto 1rem;
  }
  
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
`;

const RefreshButton = styled.button`
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.6);
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.1);
    color: white;
  }
  
  &.spinning svg {
    animation: spin 1s linear infinite;
  }
`;

// ============ TRANSLATIONS ============
const translations = {
  en: {
    title: "Ambulance En Route",
    dispatching: "Finding nearest ambulance...",
    enRoute: "Help is on the way!",
    arriving: "Ambulance arriving very soon!",
    arrived: "Ambulance has arrived!",
    eta: "ETA",
    distance: "Distance",
    traffic: "Traffic",
    source: "From",
    driver: "Driver",
    ambulanceType: "Type",
    firstAidTitle: "🩺 While You Wait",
    shareLocation: "Share Location",
    callDriver: "Call Driver",
    call108: "Call 108",
    getDirections: "Get Directions",
    backupMessage: "If condition worsens, call 108 directly",
    trafficLevels: {
      clear: "Clear",
      light: "Light",
      moderate: "Moderate",
      heavy: "Heavy",
      severe: "Severe",
      unknown: "Unknown"
    }
  },
  hi: {
    title: "एम्बुलेंस रास्ते में",
    dispatching: "निकटतम एम्बुलेंस खोज रहे हैं...",
    enRoute: "मदद आ रही है!",
    arriving: "एम्बुलेंस जल्द पहुंचेगी!",
    arrived: "एम्बुलेंस पहुंच गई!",
    eta: "ETA",
    distance: "दूरी",
    traffic: "ट्रैफिक",
    source: "से",
    driver: "ड्राइवर",
    ambulanceType: "प्रकार",
    firstAidTitle: "🩺 जब तक इंतजार करें",
    shareLocation: "लोकेशन शेयर करें",
    callDriver: "ड्राइवर को कॉल करें",
    call108: "108 कॉल करें",
    getDirections: "दिशाएं प्राप्त करें",
    backupMessage: "अगर हालत बिगड़े, सीधे 108 कॉल करें",
    trafficLevels: {
      clear: "साफ",
      light: "हल्का",
      moderate: "मध्यम",
      heavy: "भारी",
      severe: "बहुत भारी",
      unknown: "अज्ञात"
    }
  },
  mr: {
    title: "रुग्णवाहिका येत आहे",
    dispatching: "जवळची रुग्णवाहिका शोधत आहे...",
    enRoute: "मदत येत आहे!",
    arriving: "रुग्णवाहिका लवकरच पोहोचेल!",
    arrived: "रुग्णवाहिका पोहोचली!",
    eta: "ETA",
    distance: "अंतर",
    traffic: "ट्रॅफिक",
    source: "पासून",
    driver: "ड्रायव्हर",
    ambulanceType: "प्रकार",
    firstAidTitle: "🩺 वाट पाहताना",
    shareLocation: "स्थान शेअर करा",
    callDriver: "ड्रायव्हरला कॉल करा",
    call108: "108 कॉल करा",
    getDirections: "दिशा मिळवा",
    backupMessage: "स्थिती बिघडल्यास, थेट 108 वर कॉल करा",
    trafficLevels: {
      clear: "मोकळे",
      light: "हलके",
      moderate: "मध्यम",
      heavy: "जड",
      severe: "अतिजड",
      unknown: "अज्ञात"
    }
  }
};

// ============ STATUS CONFIGURATION ============
const STATUS_CONFIG = {
  searching: { color: '#F59E0B', text: 'Searching' },
  dispatched: { color: '#3B82F6', text: 'Dispatched' },
  en_route: { color: '#22C55E', text: 'En Route' },
  arriving: { color: '#22C55E', text: 'Arriving' },
  arrived: { color: '#10B981', text: 'Arrived' },
  cancelled: { color: '#EF4444', text: 'Cancelled' },
  unavailable: { color: '#6B7280', text: 'Unavailable' }
};

// ============ MAIN COMPONENT ============
export const AmbulanceETA = ({
  userLocation,
  hospitalLocation,
  emergencyType = 'general',
  triageLevel = 2,
  language = 'en',
  apiBaseUrl = API_BASE_URL,
  onClose,
  autoDispatch = false
}) => {
  const [etaData, setEtaData] = useState(null);
  const [dispatchData, setDispatchData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const refreshIntervalRef = useRef(null);
  
  const t = translations[language] || translations.en;

  // Fetch ETA
  const fetchETA = useCallback(async () => {
    if (!userLocation?.latitude || !userLocation?.longitude) {
      setError('Location not available');
      setIsLoading(false);
      return;
    }

    try {
      setIsRefreshing(true);
      
      const response = await axios.post(`${apiBaseUrl}/api/ambulance/eta`, {
        user_latitude: userLocation.latitude,
        user_longitude: userLocation.longitude,
        hospital_latitude: hospitalLocation?.latitude,
        hospital_longitude: hospitalLocation?.longitude,
        triage_level: triageLevel,
        emergency_type: emergencyType
      }, { timeout: 15000 });

      setEtaData(response.data);
      setError(null);
    } catch (err) {
      console.error('ETA fetch error:', err);
      setError('Unable to get ambulance ETA');
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, [userLocation, hospitalLocation, triageLevel, emergencyType, apiBaseUrl]);

  // Dispatch ambulance
  const dispatchAmbulance = useCallback(async () => {
    if (!userLocation?.latitude || !userLocation?.longitude) {
      return;
    }

    try {
      const response = await axios.post(`${apiBaseUrl}/api/ambulance/dispatch`, {
        user_latitude: userLocation.latitude,
        user_longitude: userLocation.longitude,
        contact_phone: '108',
        triage_level: triageLevel,
        emergency_type: emergencyType,
        language: language
      }, { timeout: 15000 });

      setDispatchData(response.data);
      if (response.data.eta) {
        setEtaData(response.data.eta);
      }
    } catch (err) {
      console.error('Dispatch error:', err);
    }
  }, [userLocation, triageLevel, emergencyType, language, apiBaseUrl]);

  // Initial fetch
  useEffect(() => {
    fetchETA();
    
    if (autoDispatch) {
      dispatchAmbulance();
    }
    
    // Auto-refresh every 30 seconds
    refreshIntervalRef.current = setInterval(fetchETA, 30000);
    
    return () => {
      if (refreshIntervalRef.current) {
        clearInterval(refreshIntervalRef.current);
      }
    };
  }, [fetchETA, autoDispatch, dispatchAmbulance]);

  // Share location via WhatsApp
  const shareLocationWhatsApp = () => {
    if (!userLocation) return;
    
    const message = encodeURIComponent(
      `🚨 Emergency! I need help!\n\n📍 My Location:\nhttps://www.google.com/maps?q=${userLocation.latitude},${userLocation.longitude}\n\n🚑 Ambulance ETA: ${etaData?.eta_display || 'Calculating...'}\n\nPlease help!`
    );
    window.open(`https://wa.me/?text=${message}`, '_blank');
  };

  // Get directions to source
  const getDirections = () => {
    if (!etaData?.source_latitude || !etaData?.source_longitude) return;
    
    const url = userLocation
      ? `https://www.google.com/maps/dir/?api=1&origin=${userLocation.latitude},${userLocation.longitude}&destination=${etaData.source_latitude},${etaData.source_longitude}&travelmode=driving`
      : `https://www.google.com/maps?q=${etaData.source_latitude},${etaData.source_longitude}`;
    
    window.open(url, '_blank');
  };

  // Calculate progress percentage
  const calculateProgress = () => {
    if (!etaData) return 0;
    
    if (etaData.status === 'arrived') return 100;
    if (etaData.status === 'arriving') return 90;
    
    // Estimate based on typical 15-minute journey
    const maxEta = 20;
    const currentEta = etaData.eta_max_minutes || 15;
    const progress = Math.min(100, Math.max(0, ((maxEta - currentEta) / maxEta) * 100));
    return Math.round(progress);
  };

  // Get status color
  const getStatusColor = () => {
    if (!etaData) return '#F59E0B';
    return STATUS_CONFIG[etaData.status]?.color || '#22C55E';
  };

  // Get traffic text
  const getTrafficText = () => {
    if (!etaData?.traffic_condition) return t.trafficLevels.unknown;
    return t.trafficLevels[etaData.traffic_condition] || etaData.traffic_condition;
  };

  if (isLoading) {
    return (
      <ETAContainer $statusColor="#F59E0B">
        <LoadingState>
          <div className="spinner" />
          <p>{t.dispatching}</p>
        </LoadingState>
      </ETAContainer>
    );
  }

  if (error && !etaData) {
    return (
      <ETAContainer $statusColor="#EF4444">
        <ETAHeader>
          <ETATitle><FaAmbulance /> {t.title}</ETATitle>
        </ETAHeader>
        <EmergencyBackup>
          <div className="message">{error}</div>
          <a href="tel:108"><FaPhoneAlt /> Call 108</a>
        </EmergencyBackup>
      </ETAContainer>
    );
  }

  const statusColor = getStatusColor();
  const progress = calculateProgress();

  return (
    <ETAContainer
      $statusColor={statusColor}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
    >
      {/* Header */}
      <ETAHeader>
        <ETATitle>
          <FaAmbulance />
          {t.title}
        </ETATitle>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <StatusBadge $color={statusColor}>
            {STATUS_CONFIG[etaData?.status]?.text || 'En Route'}
          </StatusBadge>
          <RefreshButton 
            onClick={fetchETA} 
            className={isRefreshing ? 'spinning' : ''}
            title="Refresh ETA"
          >
            <FaSync />
          </RefreshButton>
        </div>
      </ETAHeader>

      {/* ETA Display */}
      <ETADisplay>
        <AmbulanceIcon $color={statusColor}>
          <FaAmbulance />
        </AmbulanceIcon>
        <ETATime>
          {etaData?.eta_display || '10-15'}
          {!etaData?.eta_display && <span className="unit">mins</span>}
        </ETATime>
        <ETASubtext>
          {etaData?.status === 'arriving' ? t.arriving : 
           etaData?.status === 'arrived' ? t.arrived : t.enRoute}
        </ETASubtext>
      </ETADisplay>

      {/* Progress Bar */}
      <ProgressSection>
        <ProgressBar>
          <ProgressFill $progress={progress} />
        </ProgressBar>
        <ProgressLabels>
          <span>Dispatched</span>
          <span>{progress}%</span>
          <span>Arrived</span>
        </ProgressLabels>
      </ProgressSection>

      {/* Info Grid */}
      <InfoGrid>
        <InfoCard $iconColor="#3B82F6">
          <div className="icon"><FaRoute /></div>
          <div className="label">{t.distance}</div>
          <div className="value">{etaData?.distance_display || '3.2 km'}</div>
        </InfoCard>
        <InfoCard $iconColor="#F59E0B">
          <div className="icon"><FaClock /></div>
          <div className="label">{t.traffic}</div>
          <div className="value">{getTrafficText()}</div>
        </InfoCard>
      </InfoGrid>

      {/* Driver Info */}
      {etaData?.driver_name && (
        <DriverInfo>
          <DriverAvatar>
            {etaData.driver_name.charAt(0)}
          </DriverAvatar>
          <DriverDetails>
            <div className="name">{etaData.driver_name}</div>
            <div className="type">{etaData.ambulance_type || 'BLS'} Ambulance • {etaData.source_name}</div>
          </DriverDetails>
          <CallDriverButton href="tel:108" title={t.callDriver}>
            <FaPhoneAlt />
          </CallDriverButton>
        </DriverInfo>
      )}

      {/* First Aid Tips */}
      {etaData?.first_aid_tips && etaData.first_aid_tips.length > 0 && (
        <FirstAidSection>
          <FirstAidTitle>
            <FaFirstAid />
            {t.firstAidTitle}
          </FirstAidTitle>
          <FirstAidList>
            {etaData.first_aid_tips.slice(0, 4).map((tip, index) => (
              <li key={index}>{tip}</li>
            ))}
          </FirstAidList>
        </FirstAidSection>
      )}

      {/* Action Buttons */}
      <ActionButtons>
        <ActionButton
          as="a"
          href="tel:108"
          $bgColor="rgba(220, 38, 38, 0.2)"
          $borderColor="rgba(220, 38, 38, 0.4)"
          $color="#EF4444"
          $hoverBg="rgba(220, 38, 38, 0.3)"
        >
          <FaPhoneAlt />
          {t.call108}
        </ActionButton>
        
        <ActionButton onClick={shareLocationWhatsApp}>
          <FaWhatsapp style={{ color: '#25D366' }} />
          {t.shareLocation}
        </ActionButton>
      </ActionButtons>

      {/* Emergency Backup */}
      <EmergencyBackup>
        <div className="message">
          <FaExclamationTriangle style={{ marginRight: '0.5rem', color: '#F59E0B' }} />
          {t.backupMessage}
        </div>
        <a href="tel:108">
          <FaPhoneAlt style={{ marginRight: '0.5rem' }} />
          108
        </a>
      </EmergencyBackup>
    </ETAContainer>
  );
};

export default AmbulanceETA;
