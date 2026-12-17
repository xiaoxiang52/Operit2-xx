#ifndef RUNNER_OPERIT_APP_IDENTITY_H_
#define RUNNER_OPERIT_APP_IDENTITY_H_

#ifdef OPERIT_DEBUG_VARIANT
#define OPERIT_APP_NAME "Operit2 Debug"
#define OPERIT_APP_DATA_DIRECTORY "operit2-debug"
#define OPERIT_GTK_APP_ID APPLICATION_ID ".debug"
#define OPERIT_PLUGIN_SDK_BUS_NAME "org.operit.PluginSdk.i6465627567"
#define OPERIT_PLUGIN_SDK_INSTANCE "debug"
#define OPERIT_DEBUG_ENV_VALUE "1"
#else
#define OPERIT_APP_NAME "Operit2"
#define OPERIT_APP_DATA_DIRECTORY "operit2"
#define OPERIT_GTK_APP_ID APPLICATION_ID
#define OPERIT_PLUGIN_SDK_BUS_NAME "org.operit.PluginSdk"
#define OPERIT_PLUGIN_SDK_INSTANCE ""
#define OPERIT_DEBUG_ENV_VALUE "0"
#endif


// === rebrand: 独立显示名（窗口标题等可见处使用；内部标识仍用 OPERIT_APP_NAME）===
#ifdef OPERIT_DEBUG_VARIANT
#define OPERIT_APP_DISPLAY_NAME "字都智能体 Debug"
#else
#define OPERIT_APP_DISPLAY_NAME "字都智能体"
#endif

#endif
