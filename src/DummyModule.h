#pragma once
#include "DummyChannel.h"
#include "OpenBUS.h"
#ifdef ARDUINO_ARCH_RP2040
    #ifndef OPENBUS_USB_EXCHANGE_IGNORE
        #include "UsbExchangeModule.h"
    #endif
#endif

class DummyModule : public OpenBUS::Module
{
  private:
    uint32_t _timer1 = 0;
    uint32_t _timer2 = 0;
    uint8_t _currentChannel = 0;
    DummyChannel *_channels[DMY_ChannelCount];
    OpenBUS::Flash::Driver *_dummyStorage = nullptr;

    void setupCustomFlash();
    void setupChannels();
#ifdef ARDUINO_ARCH_RP2040
    #ifndef OPENBUS_USB_EXCHANGE_IGNORE
    void registerUsbExchangeCallbacks();
    #endif
#endif

  public:
    DummyModule();
    void loop(bool configured) override;
    void setup(bool configured) override;
#ifdef OPENBUS_DUALCORE
    void loop1(bool configured) override;
    void setup1(bool configured) override;
#endif
    const std::string name() override;
    const std::string version() override;
    void processInputKo(GroupObject &ko) override;
    bool processCommand(const std::string cmd, bool diagnoseKo);
    void showHelp() override;
};

extern DummyModule openbusDummyModule;