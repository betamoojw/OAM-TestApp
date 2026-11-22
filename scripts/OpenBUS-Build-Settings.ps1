# set product names, allows mapping of (devel) name in Project to a more consistent name in release
$settings = lib/OGM-Common/scripts/build/OpenBUS-Build-Settings.ps1 $args[0] "DummyModule" "DummyModule"

$settings.sourceName="DummyModule"  
$settings.targetName="DummyModule"
$settings.releaseName = "TestApp" # the product XML is src/TestApp.xml

Return $settings