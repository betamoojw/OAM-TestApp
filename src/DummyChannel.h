#pragma once
#include "OpenBUS.h"

class DummyChannel : public OpenBUS::Channel
{
  private:

  public:
    DummyChannel(uint8_t index);
    const std::string name() override;
    void setup() override;
    void loop() override;

};