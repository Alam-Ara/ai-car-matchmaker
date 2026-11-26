import React, { useState, useEffect, useRef } from 'react';
import './App.css';

// SVG Icons for Premium Styling
const CheckIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00fa9a" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="20 6 9 17 4 12"></polyline>
  </svg>
);

const UserIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
    <circle cx="12" cy="7" r="4"></circle>
  </svg>
);

const RobotIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
    <path d="M12 2v2"></path>
    <path d="M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2"></path>
    <path d="M9 16h6"></path>
    <path d="M8 12h.01"></path>
    <path d="M16 12h.01"></path>
  </svg>
);

const ReceiptIcon = () => (
  <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
    <line x1="18" y1="8" x2="22" y2="8"></line>
    <line x1="18" y1="12" x2="22" y2="12"></line>
    <line x1="18" y1="16" x2="22" y2="16"></line>
    <rect x="2" y="2" width="16" height="20" rx="2"></rect>
    <path d="M6 6h8"></path>
    <path d="M6 10h8"></path>
    <path d="M6 14h8"></path>
    <path d="M6 18h5"></path>
  </svg>
);

export default function App() {
  const [messages, setMessages] = useState([]);
  const [slots, setSlots] = useState({
    intent: null,
    budget: null,
    car_type: null,
    target_date: null,
    selected_car_id: null,
    customer_name: null,
    customer_email: null,
    customer_license: null,
    checkout_step: 'none'
  });
  const [activeComponent, setActiveComponent] = useState('none');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [inputText, setInputText] = useState('');
  
  // Interactive Sliders/Inputs state
  const [sliderVal, setSliderVal] = useState(60000);
  const [dateVal, setDateVal] = useState('');

  // Checkout form inputs state
  const [formName, setFormName] = useState('');
  const [formEmail, setFormEmail] = useState('');
  const [formLicense, setFormLicense] = useState('');
  const [formErrors, setFormErrors] = useState({});

  // Payment form inputs state
  const [cardNo, setCardNo] = useState('');
  const [cardExpiry, setCardExpiry] = useState('');
  const [cardCvv, setCardCvv] = useState('');
  const [cardErrors, setCardErrors] = useState({});

  const sessionIdRef = useRef(`session-${Math.random().toString(36).substring(2, 9)}`);
  const chatEndRef = useRef(null);

  useEffect(() => {
    startSession();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  useEffect(() => {
    if (slots.intent === 'rent') {
      setSliderVal(1200);
    } else {
      setSliderVal(60000);
    }
  }, [slots.intent]);

  // Sync state values when slots update
  useEffect(() => {
    if (slots.customer_name) setFormName(slots.customer_name);
    if (slots.customer_email) setFormEmail(slots.customer_email);
    if (slots.customer_license) setFormLicense(slots.customer_license);
  }, [slots]);

  const startSession = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8080/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sessionId: sessionIdRef.current,
          message: '/reset'
        })
      });
      const data = await response.json();
      if (data.error) {
        setMessages([{ sender: 'agent', text: `Error: ${data.details || data.error}` }]);
      } else {
        setMessages([{ sender: 'agent', text: data.response }]);
        setSlots(data.slots || {});
        setActiveComponent(data.component || 'none');
        setResults(data.results || []);
      }
    } catch (err) {
      setMessages([{ sender: 'agent', text: 'Unable to connect to the Spring Boot Gateway. Make sure it is running on port 8080.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (textToSend) => {
    if (!textToSend.trim()) return;

    // Mask payment details or details format from raw chat bubbles
    let bubbleText = textToSend;
    if (textToSend.startsWith("Customer Form Submitted:")) {
      bubbleText = "📝 Submitted details form.";
    } else if (textToSend.startsWith("Payment Confirmed:")) {
      bubbleText = "💳 Mock payment submitted.";
    } else if (textToSend.startsWith("Book car ID:")) {
      const carId = textToSend.split(":")[1].strip;
      bubbleText = `Selected option to proceed with booking.`;
    }

    setMessages(prev => [...prev, { sender: 'user', text: bubbleText }]);
    setInputText('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8080/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sessionId: sessionIdRef.current,
          message: textToSend
        })
      });
      const data = await response.json();
      if (data.error) {
        setMessages(prev => [...prev, { sender: 'agent', text: `Failed to process: ${data.details || data.error}` }]);
      } else {
        setMessages(prev => [...prev, { sender: 'agent', text: data.response }]);
        setSlots(data.slots || {});
        setActiveComponent(data.component || 'none');
        setResults(data.results || []);
      }
    } catch (err) {
      setMessages(prev => [...prev, { sender: 'agent', text: 'Error communicating with server.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    sessionIdRef.current = `session-${Math.random().toString(36).substring(2, 9)}`;
    setMessages([]);
    setSlots({
      intent: null,
      budget: null,
      car_type: null,
      target_date: null,
      selected_car_id: null,
      customer_name: null,
      customer_email: null,
      customer_license: null,
      checkout_step: 'none'
    });
    setActiveComponent('none');
    setResults([]);
    setFormName('');
    setFormEmail('');
    setFormLicense('');
    setCardNo('');
    setCardExpiry('');
    setCardCvv('');
    setFormErrors({});
    setCardErrors({});
    startSession();
  };

  // Input Handlers and Formatting
  const handleCardNoChange = (e) => {
    let value = e.target.value.replace(/\D/g, '');
    if (value.length > 16) value = value.substring(0, 16);
    // Format in groups of 4: "XXXX XXXX XXXX XXXX"
    const matches = value.match(/\d{1,4}/g);
    setCardNo(matches ? matches.join(' ') : '');
  };

  const handleCardExpiryChange = (e) => {
    let value = e.target.value.replace(/\D/g, '');
    if (value.length > 4) value = value.substring(0, 4);
    if (value.length > 2) {
      setCardExpiry(`${value.slice(0, 2)}/${value.slice(2)}`);
    } else {
      setCardExpiry(value);
    }
  };

  const handleCardCvvChange = (e) => {
    let value = e.target.value.replace(/\D/g, '');
    if (value.length > 3) value = value.substring(0, 3);
    setCardCvv(value);
  };

  // Validations
  const validateForm = () => {
    const errors = {};
    if (!formName.trim()) errors.name = "Full name is required";
    if (!formEmail.trim()) {
      errors.email = "Email address is required";
    } else if (!/\S+@\S+\.\S+/.test(formEmail)) {
      errors.email = "Invalid email format";
    }
    if (!formLicense.trim()) errors.license = "Driver license is required";
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const validateCard = () => {
    const errors = {};
    const cleanCard = cardNo.replace(/\s/g, '');
    if (cleanCard.length !== 16) errors.cardNo = "Card number must be 16 digits";
    if (cardExpiry.length !== 5) errors.cardExpiry = "Expiry date must be MM/YY";
    if (cardCvv.length !== 3) errors.cardCvv = "CVV must be 3 digits";
    setCardErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleFormSubmit = () => {
    if (validateForm()) {
      handleSendMessage(`Customer Form Submitted: Name=${formName}, Email=${formEmail}, License=${formLicense}`);
    }
  };

  const handleCardSubmit = () => {
    if (validateCard()) {
      handleSendMessage(`Payment Confirmed: Card=${cardNo}`);
    }
  };

  // Stage progress indicator helper
  const getCurrentStage = () => {
    if (slots.checkout_step === 'none' || !slots.checkout_step) return 1;
    if (slots.checkout_step === 'form') return 2;
    if (slots.checkout_step === 'payment') return 3;
    if (slots.checkout_step === 'confirmed') return 4;
    return 1;
  };

  // Render Widget based on activeComponent
  const renderWidget = () => {
    switch (activeComponent) {
      case 'intent_selector':
        return (
          <div className="widget-card animate-slideup">
            <h3>Select Action</h3>
            <div className="btn-group">
              <button className="btn btn-primary" onClick={() => handleSendMessage("Buy")}>
                🚙 Buy a Vehicle
              </button>
              <button className="btn btn-accent" onClick={() => handleSendMessage("Rent")}>
                🔑 Rent a Vehicle
              </button>
            </div>
          </div>
        );
        
      case 'budget_slider':
        const isRent = slots.intent === 'rent';
        const minVal = isRent ? 300 : 15000;
        const maxVal = isRent ? 3500 : 150000;
        const stepVal = isRent ? 100 : 5000;
        
        return (
          <div className="widget-card animate-slideup">
            <h3>Set Maximum Budget</h3>
            <p className="slider-hint">
              Selected: <span className="highlight">
                {isRent ? `$${sliderVal}/month` : `$${sliderVal.toLocaleString()}`}
              </span>
            </p>
            <input 
              type="range" 
              className="custom-range"
              min={minVal} 
              max={maxVal} 
              step={stepVal}
              value={sliderVal} 
              onChange={(e) => setSliderVal(Number(e.target.value))}
            />
            <div className="range-labels">
              <span>{isRent ? '$300/mo' : '$15k'}</span>
              <span>{isRent ? '$3.5k/mo' : '$150k+'}</span>
            </div>
            <button className="btn btn-primary btn-block mt-4" onClick={() => handleSendMessage(sliderVal.toString())}>
              Confirm Budget
            </button>
          </div>
        );
        
      case 'car_type_selector':
        const bodyStyles = [
          { name: 'SUV', icon: '🚙', desc: 'Spacious & Rugged' },
          { name: 'Sedan', icon: '🚗', desc: 'Comfortable & Efficient' },
          { name: 'Coupe', icon: '🏎️', desc: 'Sleek & Sporty' },
          { name: 'Convertible', icon: '🎛️', desc: 'Exciting Open-Air' },
          { name: 'Hatchback', icon: '📦', desc: 'Compact & Handy' },
          { name: 'Wagon', icon: '🚞', desc: 'Versatile Estate' },
          { name: 'Minivan', icon: '🚌', desc: 'Family Spaceship' },
          { name: 'Pickup', icon: '🛻', desc: 'Utility Workhorse' },
          { name: 'Hybrid', icon: '🔌', desc: 'Dual Energy Eco' },
          { name: 'Electric', icon: '⚡', desc: 'Full Electric Future' }
        ];
        return (
          <div className="widget-card animate-slideup scrollable-grid-card">
            <h3>Choose Style Category</h3>
            <div className="styles-grid">
              {bodyStyles.map(style => (
                <div key={style.name} className="style-item" onClick={() => handleSendMessage(style.name)}>
                  <div className="style-icon">{style.icon}</div>
                  <div className="style-name">{style.name}</div>
                  <div className="style-desc">{style.desc}</div>
                </div>
              ))}
            </div>
          </div>
        );
        
      case 'date_picker':
        return (
          <div className="widget-card animate-slideup">
            <h3>Select Required Date</h3>
            <div className="date-picker-group">
              <input 
                type="date" 
                className="custom-date" 
                value={dateVal}
                min={new Date().toISOString().split('T')[0]}
                onChange={(e) => setDateVal(e.target.value)}
              />
              <button 
                className="btn btn-primary" 
                disabled={!dateVal} 
                onClick={() => handleSendMessage(dateVal)}
              >
                Confirm Date
              </button>
            </div>
          </div>
        );
        
      case 'ranked_results':
        return (
          <div className="widget-card animate-slideup wide-widget">
            <h3>Your Top Matches</h3>
            <div className="results-list">
              {results.length > 0 ? (
                results.map((car, idx) => (
                  <div key={car.id} className="car-card">
                    <div className="car-rank">#{idx + 1}</div>
                    <div className="car-info">
                      <div className="car-header">
                        <span className="car-model">{car.model}</span>
                        <span className="car-price">
                          {car.intent === 'rent' ? `$${car.price}/mo` : `$${car.price.toLocaleString()}`}
                        </span>
                      </div>
                      <div className="car-meta">
                        <span>🏷️ {car.type}</span>
                        <span>🏢 {car.brand}</span>
                        <span>📅 Available: {car.availability_date}</span>
                        <span>📍 {car.source}</span>
                      </div>
                      <div className="car-explanation">{car.explanation}</div>
                      <button 
                        className="btn btn-accent btn-sm mt-3"
                        onClick={() => handleSendMessage(`Book car ID: ${car.id}`)}
                      >
                        ⚡ Book / Purchase Now
                      </button>
                    </div>
                  </div>
                ))
              ) : (
                <p className="no-results">No cars found matching your specifications. Click Reset to adjust criteria.</p>
              )}
            </div>
          </div>
        );

      case 'checkout_form':
        return (
          <div className="widget-card animate-slideup form-widget">
            <h3>Enter Customer Information</h3>
            <div className="form-group">
              <label>Full Name</label>
              <input 
                type="text" 
                placeholder="e.g. John Doe"
                value={formName}
                onChange={(e) => setFormName(e.target.value)}
                className={formErrors.name ? 'error' : ''}
              />
              {formErrors.name && <span className="error-text">{formErrors.name}</span>}
            </div>
            <div className="form-group">
              <label>Email Address</label>
              <input 
                type="email" 
                placeholder="e.g. john@example.com"
                value={formEmail}
                onChange={(e) => setFormEmail(e.target.value)}
                className={formErrors.email ? 'error' : ''}
              />
              {formErrors.email && <span className="error-text">{formErrors.email}</span>}
            </div>
            <div className="form-group">
              <label>Driver's License Number</label>
              <input 
                type="text" 
                placeholder="e.g. DL-9876543"
                value={formLicense}
                onChange={(e) => setFormLicense(e.target.value)}
                className={formErrors.license ? 'error' : ''}
              />
              {formErrors.license && <span className="error-text">{formErrors.license}</span>}
            </div>
            <button className="btn btn-primary btn-block mt-4" onClick={handleFormSubmit}>
              Continue to Payment
            </button>
          </div>
        );

      case 'payment_checkout':
        // Card type detection helper
        const isMaster = cardNo.startsWith('5');
        const cardBrand = isMaster ? 'Mastercard' : 'Visa';
        const cardLogo = isMaster ? '🟠 🟡' : '🔹 Visa';
        
        return (
          <div className="widget-card animate-slideup payment-widget">
            <h3>Secure Mock Payment</h3>
            
            {/* Live Credit Card Visual Mock */}
            <div className="credit-card-preview">
              <div className="card-top">
                <span className="card-chip">🪙</span>
                <span className="card-brand-logo">{cardLogo}</span>
              </div>
              <div className="card-number">
                {cardNo || '•••• •••• •••• ••••'}
              </div>
              <div className="card-bottom">
                <div className="card-holder">
                  <span className="lbl">CARDHOLDER</span>
                  <span className="val">{formName.toUpperCase() || 'YOUR NAME'}</span>
                </div>
                <div className="card-expire">
                  <span className="lbl">EXPIRES</span>
                  <span className="val">{cardExpiry || 'MM/YY'}</span>
                </div>
              </div>
            </div>

            <div className="form-group">
              <label>Card Number</label>
              <input 
                type="text" 
                placeholder="1111 2222 3333 4444"
                value={cardNo}
                onChange={handleCardNoChange}
                className={cardErrors.cardNo ? 'error' : ''}
              />
              {cardErrors.cardNo && <span className="error-text">{cardErrors.cardNo}</span>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Expiration Date</label>
                <input 
                  type="text" 
                  placeholder="MM/YY"
                  value={cardExpiry}
                  onChange={handleCardExpiryChange}
                  className={cardErrors.cardExpiry ? 'error' : ''}
                />
                {cardErrors.cardExpiry && <span className="error-text">{cardErrors.cardExpiry}</span>}
              </div>
              <div className="form-group">
                <label>CVV / CVC</label>
                <input 
                  type="password" 
                  placeholder="•••"
                  value={cardCvv}
                  onChange={handleCardCvvChange}
                  className={cardErrors.cardCvv ? 'error' : ''}
                />
                {cardErrors.cardCvv && <span className="error-text">{cardErrors.cardCvv}</span>}
              </div>
            </div>
            
            <button className="btn btn-accent btn-block mt-4" onClick={handleCardSubmit}>
              Confirm & Execute Payment
            </button>
          </div>
        );

      case 'booking_confirmation':
        const receipt = results[0] || {};
        return (
          <div className="widget-card animate-slideup confirmation-widget">
            <div className="success-icon-banner">
              <div className="success-badge">✓</div>
            </div>
            <h3>Booking Confirmed</h3>
            <p className="conf-sub">Your mock transaction was completed successfully.</p>
            
            {/* Invoice Layout */}
            <div className="invoice-box">
              <div className="invoice-header">
                <ReceiptIcon />
                <div>
                  <span className="inv-title">TRANSACTION RECEIPT</span>
                  <span className="inv-code">{receipt.confirmation_code}</span>
                </div>
              </div>
              <div className="invoice-body">
                <div className="inv-row">
                  <span>Customer Name:</span>
                  <strong>{receipt.customer_name}</strong>
                </div>
                <div className="inv-row">
                  <span>Vehicle Model:</span>
                  <strong>{receipt.model}</strong>
                </div>
                <div className="inv-row">
                  <span>Dealership/Agency:</span>
                  <strong>{receipt.source}</strong>
                </div>
                <div className="inv-row">
                  <span>Transaction Type:</span>
                  <strong>{receipt.intent === 'rent' ? 'Monthly Rental' : 'Full Purchase'}</strong>
                </div>
                <div className="invoice-divider"></div>
                <div className="inv-row total">
                  <span>Amount Charged:</span>
                  <strong>{receipt.intent === 'rent' ? `$${receipt.price}/mo` : `$${receipt.price?.toLocaleString()}`}</strong>
                </div>
              </div>
            </div>

            <button className="btn btn-outline btn-block mt-4" onClick={handleReset}>
              🔄 Start New Matchmaker
            </button>
          </div>
        );
        
      default:
        return (
          <div className="widget-card animate-fadein empty-widget">
            <p>Agent is evaluating your answers...</p>
          </div>
        );
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="brand-logo">
          <div className="logo-circle">M</div>
          <h1>BMW Challenge Matchmaker</h1>
        </div>
        
        {/* Multistep Progress Indicator */}
        <div className="stages-tracker">
          <div className={`stage-step ${getCurrentStage() >= 1 ? 'active' : ''} ${getCurrentStage() > 1 ? 'completed' : ''}`}>
            <span className="step-num">1</span>
            <span className="step-name">Matchmaking</span>
          </div>
          <div className="stage-connector"></div>
          <div className={`stage-step ${getCurrentStage() >= 2 ? 'active' : ''} ${getCurrentStage() > 2 ? 'completed' : ''}`}>
            <span className="step-num">2</span>
            <span className="step-name">Details</span>
          </div>
          <div className="stage-connector"></div>
          <div className={`stage-step ${getCurrentStage() >= 3 ? 'active' : ''} ${getCurrentStage() > 3 ? 'completed' : ''}`}>
            <span className="step-num">3</span>
            <span className="step-name">Payment</span>
          </div>
          <div className="stage-connector"></div>
          <div className={`stage-step ${getCurrentStage() >= 4 ? 'active' : ''}`}>
            <span className="step-num">4</span>
            <span className="step-name">Receipt</span>
          </div>
        </div>

        <button className="btn-reset-header" onClick={handleReset}>
          Reset Session
        </button>
      </header>

      <div className="main-layout">
        {/* Left Side: Conversational Chat */}
        <section className="chat-section">
          <div className="chat-window">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message-bubble ${msg.sender === 'user' ? 'user' : 'agent'}`}>
                <div className="avatar">
                  {msg.sender === 'user' ? <UserIcon /> : <RobotIcon />}
                </div>
                <div className="message-content">
                  <p>{msg.text}</p>
                </div>
              </div>
            ))}
            {loading && (
              <div className="message-bubble agent typing">
                <div className="avatar"><RobotIcon /></div>
                <div className="typing-dots">
                  <span></span><span></span><span></span>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <form className="chat-input-bar" onSubmit={(e) => { e.preventDefault(); handleSendMessage(inputText); }}>
            <input 
              type="text" 
              placeholder="Type message to the agent..." 
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              disabled={loading || activeComponent === 'booking_confirmation'}
            />
            <button type="submit" className="btn-send" disabled={loading || !inputText.trim() || activeComponent === 'booking_confirmation'}>
              Send
            </button>
          </form>
        </section>

        {/* Right Side: Slot Tracker & Dynamic Widget */}
        <section className="dashboard-section">
          {/* Slots status board */}
          <div className="slot-tracker">
            <h3>Interview Profile</h3>
            <div className="slots-grid">
              
              <div className={`slot-card ${slots.intent ? 'filled' : 'pending'}`}>
                <div className="slot-title">Intent</div>
                <div className="slot-val">
                  {slots.intent ? (
                    <>
                      <span>{slots.intent.toUpperCase()}</span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Required</span>
                  )}
                </div>
              </div>

              <div className={`slot-card ${slots.budget ? 'filled' : 'pending'}`}>
                <div className="slot-title">Max Budget</div>
                <div className="slot-val">
                  {slots.budget ? (
                    <>
                      <span>
                        {slots.intent === 'rent' ? `$${slots.budget}/mo` : `$${slots.budget.toLocaleString()}`}
                      </span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Required</span>
                  )}
                </div>
              </div>

              <div className={`slot-card ${slots.car_type ? 'filled' : 'pending'}`}>
                <div className="slot-title">Style</div>
                <div className="slot-val">
                  {slots.car_type ? (
                    <>
                      <span>{slots.car_type}</span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Required</span>
                  )}
                </div>
              </div>

              <div className={`slot-card ${slots.target_date ? 'filled' : 'pending'}`}>
                <div className="slot-title">Available By</div>
                <div className="slot-val">
                  {slots.target_date ? (
                    <>
                      <span>{slots.target_date}</span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Required</span>
                  )}
                </div>
              </div>

              {/* Checkout details slot visualization */}
              <div className={`slot-card full-width-slot ${slots.selected_car_id ? 'filled' : 'pending'} ${slots.checkout_step !== 'none' ? 'visible-slot' : 'hidden-slot'}`}>
                <div className="slot-title">Selected Car Option</div>
                <div className="slot-val">
                  {slots.selected_car_id ? (
                    <>
                      <span>Car ID: #{slots.selected_car_id}</span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Pending Selection</span>
                  )}
                </div>
              </div>

              <div className={`slot-card full-width-slot ${slots.customer_name ? 'filled' : 'pending'} ${slots.checkout_step !== 'none' ? 'visible-slot' : 'hidden-slot'}`}>
                <div className="slot-title">Customer Name</div>
                <div className="slot-val">
                  {slots.customer_name ? (
                    <>
                      <span>{slots.customer_name}</span>
                      <CheckIcon />
                    </>
                  ) : (
                    <span className="pulse">Pending Details</span>
                  )}
                </div>
              </div>

            </div>
          </div>

          {/* Active widget container */}
          <div className="widget-container">
            {renderWidget()}
          </div>
        </section>
      </div>
    </div>
  );
}
