#include "DummyModule.h"
#include "HardwareConfig.h"
#include "Logic.h"
#include "OpenBUS.h"
#include "HardwareConfig/Helpers/HardwareProfileModule.h"
// #include "VirtualButtonModule.h"
// #include <async_http_client.h>

#include "FileTransferModule.h"
#ifdef ARDUINO_ARCH_RP2040
    #ifndef OPENBUS_USB_EXCHANGE_IGNORE
        #include "UsbExchangeModule.h"
    #endif
    #if defined(KNX_IP_LAN) || defined(KNX_IP_WIFI)
        #include "NetworkModule.h"
    #endif
#endif

#ifdef ARDUINO_ARCH_ESP32
    #if defined(KNX_IP_LAN) || defined(KNX_IP_WIFI)
        #include "NetworkModule.h"
    #endif

#endif

uint32_t _debugCore0 = 0;
uint32_t _debugCore1 = 0;

bool func1test = false;
bool func2test = false;
bool func3test = false;
bool core1_separate_stack = true;

// AsyncHTTPClient http;
// #include "SPI.h"
// #include <ELECHOUSE_CC1101_SRC_DRV.h>

void setup()
{
    openbus.init();
    // openbus.addModule(1, openbusLogic);
    // openbus.addModule(2, openbusDummyModule);
    // #ifndef ARDUINO_ARCH_SAMD
    //     openbus.addModule(3, openbusVirtualButtonModule);
    // #endif

#if defined(KNX_IP_LAN) || defined(KNX_IP_WIFI)
    openbus.addModule(7, openbusNetwork);
#endif

#ifdef ARDUINO_ARCH_RP2040
    #ifndef OPENBUS_USB_EXCHANGE_IGNORE
    openbus.addModule(8, openbusUsbExchangeModule);
    #endif
#endif
    openbus.addModule(9, openbusFileTransferModule);

    openbus.addModule(10, openbusHardwareProfileModule); // device query and check of the hardware selected in ETS
    openbus.setup();
#ifdef FUNC1_BUTTON_PIN
    openbus.func1Button.onShortClick([]() -> void {
        func1test = !func1test;
        logInfo("ButtonTest", "Func1 button short click");
    #ifdef INFO1_LED_PIN
        openbus.info1Led.on(func1test);
    #endif
    });
    openbus.func1Button.onDoubleClick([]() -> void {
        logInfo("ButtonTest", "Func1 button double click");
    #ifdef INFO1_LED_PIN
        openbus.info1Led.pulsing();
    #endif
    });
    openbus.func1Button.onLongClick([]() -> void {
        logInfo("ButtonTest", "Func1 button long click");
    #ifdef INFO1_LED_PIN
        openbus.info1Led.blinking();
    #endif
    });
#endif
#ifdef FUNC2_BUTTON_PIN
    openbus.func2Button.onShortClick([]() -> void {
        func2test = !func2test;
        logInfo("ButtonTest", "Func2 button short click");
    #ifdef INFO2_LED_PIN
        openbus.info2Led.on(func2test);
    #endif
    });
    openbus.func2Button.onDoubleClick([]() -> void {
        logInfo("ButtonTest", "Func2 button double click");
    #ifdef INFO2_LED_PIN
        openbus.info2Led.pulsing();
    #endif
    });
    openbus.func2Button.onLongClick([]() -> void {
        logInfo("ButtonTest", "Func2 button long click");
    #ifdef INFO2_LED_PIN
        openbus.info2Led.blinking();
    #endif
    });
#endif
#ifdef FUNC3_BUTTON_PIN
    openbus.func3Button.onShortClick([]() -> void {
        func3test = !func3test;
        logInfo("ButtonTest", "Func3 button short click");
    #ifdef INFO3_LED_PIN
        openbus.info3Led.on(func3test);
    #endif
    });
    openbus.func3Button.onDoubleClick([]() -> void {
        logInfo("ButtonTest", "Func3 button double click");
    #ifdef INFO3_LED_PIN
        openbus.info3Led.pulsing();
    #endif
    });
    openbus.func3Button.onLongClick([]() -> void {
        logInfo("ButtonTest", "Func3 button long click");
    #ifdef INFO3_LED_PIN
        openbus.info3Led.blinking();
    #endif
    });
#endif

    // openbus.progLed.off();
    // openbus.progLed.on();
    // openbus.progLed.blinking();
    // openbus.progLed.pulsing();
    // openbus.progLed.brightness(60);

#ifdef INFO1_LED_PIN
    openbus.info1Led.pulsing();
// openbus.info1Led.brightness(60);
#endif
#ifdef INFO2_LED_PIN
    openbus.info2Led.pulsing();
// openbus.info2Led.brightness(60);
#endif
#ifdef INFO3_LED_PIN
    openbus.info3Led.pulsing();
// openbus.info3Led.brightness(60);
#endif

    // openbusNetwork.mqtt.subscribe("awtrix_a92888/#", [](const char *topic, const void *payload, size_t payload_size) {
    //     logInfo("MQTT1", "Received message on Test1 topic: %s", topic);
    // });
    // openbusNetwork.mqtt.subscribe("awtrix_a92888/+/pv", [](const char *topic, const void *payload, size_t payload_size) {
    //     logInfo("MQTT2", "Received message on Test2 topic: %s", topic);
    // });
}

void loop()
{
    if (delayCheck(_debugCore0, 10000))
    {
        _debugCore0 = millis();
        // openbusNetwork.mqtt.publish("info", "Hello World");
        // openbusNetwork.mqtt.publishP("info", "Hello World");
    }

    openbus.loop();
    // delay(50);
}

#ifdef OPENBUS_DUALCORE
void setup1()
{
    openbus.setup1();
}

void loop1()
{
    openbus.loop1();
    _debugCore1 = millis();
}
#endif