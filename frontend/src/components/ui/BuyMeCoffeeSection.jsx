// BuyMeCoffeeSection.jsx - Professional support section with glass morphism effects
import React, { useEffect, useRef, useState } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { media } from '../../styles/breakpoints';
import { 
  FaTimes, 
  FaCoffee, 
  FaHeart, 
  FaQrcode, 
  FaRupeeSign, 
  FaCheckCircle,
  FaCreditCard,
  FaUniversity,
  FaGooglePay,
  FaPhoneAlt,
  FaClipboard,
  FaCopy
} from 'react-icons/fa';
import GooglePayQR from '../../assets/images/GooglePay_QR.png';

// Glass Morphism Modal Backdrop
const Backdrop = styled(motion.div)`
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(5px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  padding: 1rem;
`;

// Glass Morphism Modal Container
const ModalContainer = styled(motion.div)`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(25px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 25px;
  padding: 2rem;
  max-width: 550px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  color: ${props => props.theme.text};
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  display: flex;
  
  ${media.md} {
    padding: 1.5rem;
    border-radius: 20px;
  }
  
  ${media.sm} {
    padding: 1.2rem;
    border-radius: 15px;
    max-height: 85vh;
  }
  flex-direction: column;
  gap: 1.5rem;
`;

const ModalHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
`;

const Title = styled.h2`
  font-size: 1.8rem;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: linear-gradient(135deg, #c0392b, #e67e22);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 700;
`;

const CloseButton = styled.button`
  background: transparent;
  border: none;
  color: ${props => props.theme.text};
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  
  &:hover {
    background: rgba(255, 255, 255, 0.1);
    transform: scale(1.1);
  }
`;

const Content = styled.div`
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
`;

const Message = styled.p`
  font-size: 1.1rem;
  line-height: 1.8;
  color: ${props => props.theme.textSecondary};
`;

const DonationContainer = styled.div`
  margin: 1rem auto;
  width: 100%;
  max-width: 400px;
  display: flex;
  justify-content: center;
  flex-direction: column;
  align-items: center;
`;

const DonationFrame = styled.iframe`
  border: none;
  width: 100%;
  height: 550px;
  background: transparent;
  border-radius: 20px;
  margin-top: 1rem;
`;

const TabContainer = styled.div`
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
  width: 100%;
  position: relative;
  
  &:after {
    content: '';
    position: absolute;
    bottom: -10px;
    left: 10%;
    right: 10%;
    height: 1px;
    background: linear-gradient(
      90deg,
      transparent,
      rgba(255, 255, 255, 0.2) 20%,
      rgba(255, 255, 255, 0.2) 80%,
      transparent
    );
  }
`;

const Tab = styled.button`
  background: ${props => props.active ? 'rgba(255, 255, 255, 0.15)' : 'transparent'};
  border: 1px solid ${props => props.active ? 'rgba(230, 126, 34, 0.5)' : 'rgba(255, 255, 255, 0.2)'};
  border-radius: 15px;
  padding: 0.7rem 1.4rem;
  color: ${props => props.active ? props.theme.text : props.theme.textSecondary};
  font-size: 0.95rem;
  font-weight: ${props => props.active ? '600' : '500'};
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.7rem;
  box-shadow: ${props => props.active ? '0 4px 12px rgba(0, 0, 0, 0.1)' : 'none'};
  
  &:hover {
    background: rgba(255, 255, 255, 0.1);
    transform: translateY(-2px);
  }
  
  transition: all 0.3s ease;
`;

const QRCodeContainer = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  margin-top: 1rem;
`;

const QRCodeWrapper = styled.div`
  position: relative;
  padding: 1rem;
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  margin-bottom: 1.5rem;
  width: 230px;
  height: 280px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
`;

const QRImage = styled.img`
  width: 180px;
  height: 180px;
  border-radius: 12px;
  margin-bottom: 1rem;
`;

const UPIIdWrapper = styled.div`
  background: rgba(240, 240, 240, 0.95);
  border-radius: 10px;
  padding: 0.5rem 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 90%;
  margin-top: 0.5rem;
`;

const UPIText = styled.p`
  font-size: 0.9rem;
  margin: 0.5rem 0;
  color: #333;
  font-weight: ${props => props.bold ? '600' : '400'};
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const ScanInstructions = styled.div`
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 0.8rem;
  border-radius: 12px;
  margin: 1rem 0;
  border: 1px solid rgba(255, 255, 255, 0.2);
`;

const PaymentOptionsTitle = styled.h3`
  font-size: 1.1rem;
  margin: 1.5rem 0 1rem;
  color: ${props => props.theme.text};
  display: flex;
  align-items: center;
  gap: 0.7rem;
  
  &:after, &:before {
    content: '';
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    flex: 1;
  }
`;

const CopyButton = styled.button`
  background: transparent;
  border: none;
  color: #1976d2;
  cursor: pointer;
  display: flex;
  align-items: center;
  padding: 0.3rem;
  border-radius: 5px;
  
  &:hover {
    background: rgba(25, 118, 210, 0.1);
  }
  
  transition: all 0.2s ease;
`;

const AmountButtonsContainer = styled.div`
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.8rem;
  width: 100%;
  max-width: 350px;
  margin: 1rem 0;
`;

const AmountButton = styled.button`
  background: ${props => props.selected ? 'rgba(230, 126, 34, 0.3)' : 'rgba(255, 255, 255, 0.1)'};
  border: 1px solid ${props => props.selected ? 'rgba(230, 126, 34, 0.5)' : 'rgba(255, 255, 255, 0.2)'};
  border-radius: 10px;
  padding: 0.6rem 0;
  color: ${props => props.theme.text};
  font-size: 0.9rem;
  font-weight: ${props => props.selected ? '600' : '400'};
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  
  &:hover {
    background: rgba(230, 126, 34, 0.2);
  }
  
  transition: all 0.2s ease;
`;

const CustomAmountInput = styled.input`
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  padding: 0.6rem 1rem;
  color: ${props => props.theme.text};
  font-size: 0.9rem;
  width: 100%;
  max-width: 350px;
  text-align: center;
  
  &:focus {
    outline: none;
    border-color: rgba(230, 126, 34, 0.5);
  }
  
  &::placeholder {
    color: rgba(255, 255, 255, 0.5);
  }
`;

const PayButton = styled.a`
  background: linear-gradient(135deg, #c0392b, #e67e22);
  border: none;
  border-radius: 15px;
  padding: 0.8rem 2rem;
  color: white;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin: 1.5rem auto 0;
  text-decoration: none;
  width: fit-content;
  
  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 20px rgba(192, 57, 43, 0.3);
  }
  
  transition: all 0.3s ease;
`;

const CoffeeImage = styled.div`
  margin: 1rem auto;
  width: 120px;
  height: 120px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
`;

const ThankYouMessage = styled.p`
  font-size: 0.9rem;
  color: ${props => props.theme.textSecondary};
  margin-top: 1rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
`;

const BuyMeCoffeeSection = ({ onClose }) => {
  // Reference to the iframe for handling focus
  const iframeRef = useRef(null);
  
  // State for active tab (international or UPI)
  const [activeTab, setActiveTab] = useState('international');
  
  // State for selected amount and custom amount
  const [selectedAmount, setSelectedAmount] = useState(100);
  const [customAmount, setCustomAmount] = useState('');
  
  // Calculate final amount for UPI payment
  const finalAmount = customAmount !== '' ? customAmount : selectedAmount;
  
  // Generate UPI payment link
  const generateUPILink = () => {
    return `upi://pay?pa=jabhijeet789-1@oksbi&pn=Abhijeet%20Joshi&am=${finalAmount}&cu=INR&tn=Support%20HealStation%20AI`;
  };
  
  // Focus the iframe when component mounts for better user experience
  useEffect(() => {
    if (iframeRef.current && activeTab === 'international') {
      // Small delay to ensure the iframe has loaded
      setTimeout(() => {
        iframeRef.current.focus();
      }, 500);
    }
  }, [activeTab]);
  
  return (
    <Backdrop
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <ModalContainer
        onClick={(e) => e.stopPropagation()}
        initial={{ scale: 0.9, opacity: 0, y: 20 }}
        animate={{ scale: 1, opacity: 1, y: 0 }}
        exit={{ scale: 0.9, opacity: 0, y: 20 }}
        transition={{ type: "spring", damping: 20 }}
      >
        <ModalHeader>
          <Title>
            <FaCoffee size={24} /> Buy Me a Coffee
          </Title>
          <CloseButton onClick={onClose}>
            <FaTimes />
          </CloseButton>
        </ModalHeader>
        
        <Content>
          <CoffeeImage>
            <FaCoffee size={60} color="#e67e22" />
          </CoffeeImage>
          
          <Message>
            If you find HealStation AI: Doctor Assistant helpful, consider buying me a coffee! Your support helps keep this project running and enables the development of new features.
          </Message>
          
          <TabContainer>
            <Tab 
              active={activeTab === 'international'} 
              onClick={() => setActiveTab('international')}
            >
              <FaCoffee size={16} /> International
            </Tab>
            <Tab 
              active={activeTab === 'upi'} 
              onClick={() => setActiveTab('upi')}
            >
              <FaQrcode size={16} /> UPI / QR Code
            </Tab>
          </TabContainer>
          
          {activeTab === 'international' ? (
            <DonationContainer>
              <DonationFrame 
                ref={iframeRef}
                src="https://www.buymeacoffee.com/widget/page/abhi5?description=Support%20HealStation%20AI&color=%23FFDD00" 
                title="Buy Abhijeet Joshi a coffee"
                loading="lazy"
              />
            </DonationContainer>
          ) : (
            <QRCodeContainer>
              <QRImage src={GooglePayQR} alt="UPI QR Code" />
              <UPIText>UPI ID: jabhijeet789-1@oksbi</UPIText>
              <UPIText>Scan the QR code or select an amount below:</UPIText>
              
              <AmountButtonsContainer>
                <AmountButton 
                  selected={selectedAmount === 10 && customAmount === ''} 
                  onClick={() => {
                    setSelectedAmount(10);
                    setCustomAmount('');
                  }}
                >
                  <FaRupeeSign size={12} /> 10
                </AmountButton>
                <AmountButton 
                  selected={selectedAmount === 50 && customAmount === ''} 
                  onClick={() => {
                    setSelectedAmount(50);
                    setCustomAmount('');
                  }}
                >
                  <FaRupeeSign size={12} /> 50
                </AmountButton>
                <AmountButton 
                  selected={selectedAmount === 100 && customAmount === ''} 
                  onClick={() => {
                    setSelectedAmount(100);
                    setCustomAmount('');
                  }}
                >
                  <FaRupeeSign size={12} /> 100
                </AmountButton>
                <AmountButton 
                  selected={selectedAmount === 500 && customAmount === ''} 
                  onClick={() => {
                    setSelectedAmount(500);
                    setCustomAmount('');
                  }}
                >
                  <FaRupeeSign size={12} /> 500
                </AmountButton>
                <AmountButton 
                  selected={selectedAmount === 1000 && customAmount === ''} 
                  onClick={() => {
                    setSelectedAmount(1000);
                    setCustomAmount('');
                  }}
                >
                  <FaRupeeSign size={12} /> 1000
                </AmountButton>
                <AmountButton 
                  selected={customAmount !== ''} 
                  onClick={() => document.getElementById('custom-amount').focus()}
                >
                  Custom
                </AmountButton>
              </AmountButtonsContainer>
              
              {customAmount !== '' && (
                <CustomAmountInput 
                  id="custom-amount"
                  type="number" 
                  placeholder="Enter custom amount" 
                  value={customAmount} 
                  onChange={(e) => setCustomAmount(e.target.value)}
                />
              )}
              
              {!customAmount && selectedAmount === 0 && (
                <CustomAmountInput 
                  id="custom-amount"
                  type="number" 
                  placeholder="Enter custom amount" 
                  value={customAmount} 
                  onChange={(e) => setCustomAmount(e.target.value)}
                />
              )}
              
              <PayButton href={generateUPILink()}>
                <FaRupeeSign size={16} /> Pay {finalAmount} via UPI
              </PayButton>
            </QRCodeContainer>
          )}
          
          <ThankYouMessage>
            <FaHeart size={14} color="#e74c3c" /> Thank you for your support!
          </ThankYouMessage>
        </Content>
      </ModalContainer>
    </Backdrop>
  );
};

export default BuyMeCoffeeSection;
