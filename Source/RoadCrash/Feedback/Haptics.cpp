#include "Feedback/Haptics.h"

#include "RoadCrash.h"

#if PLATFORM_ANDROID
#include "Android/AndroidJavaEnv.h"
#include <jni.h>
#endif

EHaptic Haptics::ForEvent(ERunEvent Event)
{
	return Event == ERunEvent::ObstacleHit ? EHaptic::Crash : EHaptic::None;
}

EHaptic Haptics::ForState(ERunState State)
{
	switch (State)
	{
	case ERunState::Failed: return EHaptic::Failed;
	case ERunState::Completed: return EHaptic::Completed;
	default: return EHaptic::None;
	}
}

TConstArrayView<int64> Haptics::GetPattern(EHaptic Haptic)
{
	static constexpr int64 Crash[] = {0, 70};
	static constexpr int64 Failed[] = {0, 100, 90, 200};
	static constexpr int64 Completed[] = {0, 40, 80, 40, 80, 110};
	static constexpr int64 SwitchedOn[] = {0, 50};
	switch (Haptic)
	{
	case EHaptic::Crash: return Crash;
	case EHaptic::Failed: return Failed;
	case EHaptic::Completed: return Completed;
	case EHaptic::SwitchedOn: return SwitchedOn;
	default: return {};
	}
}

#if PLATFORM_ANDROID
/** vibrator.vibrate(VibrationEffect.createWaveform(Pattern, -1), new AudioAttributes.Builder().setUsage(USAGE_GAME).build()) */
static bool Vibrate(JNIEnv* Env, TConstArrayView<int64> Pattern)
{
	constexpr jint UsageGame = 14;   // AudioAttributes.USAGE_GAME
	constexpr jint DoNotRepeat = -1;
	// This form of vibrate() exists on every supported Android version, from API 26. Its replacement needs API 33.
	auto Class = [Env](const char* Name) { return Env->ExceptionCheck() ? nullptr : Env->FindClass(Name); };
	auto Method = [Env](jclass Owner, const char* Name, const char* Signature) { return Owner ? Env->GetMethodID(Owner, Name, Signature) : nullptr; };

	const jobject Activity = AndroidJavaEnv::GetGameActivityThis();
	const jmethodID GetService = Method(Class("android/content/Context"), "getSystemService", "(Ljava/lang/String;)Ljava/lang/Object;");
	if (!Activity || !GetService) { return false; }
	const jobject Vibrator = Env->CallObjectMethod(Activity, GetService, Env->NewStringUTF("vibrator"));
	if (Env->ExceptionCheck() || !Vibrator) { return false; }

	const jclass EffectClass = Class("android/os/VibrationEffect");
	const jmethodID CreateWaveform = EffectClass ? Env->GetStaticMethodID(EffectClass, "createWaveform", "([JI)Landroid/os/VibrationEffect;") : nullptr;
	const jclass BuilderClass = Class("android/media/AudioAttributes$Builder");
	const jmethodID NewBuilder = Method(BuilderClass, "<init>", "()V");
	const jmethodID SetUsage = NewBuilder ? Method(BuilderClass, "setUsage", "(I)Landroid/media/AudioAttributes$Builder;") : nullptr;
	const jmethodID Build = SetUsage ? Method(BuilderClass, "build", "()Landroid/media/AudioAttributes;") : nullptr;
	const jmethodID VibrateMethod = Build ? Method(Class("android/os/Vibrator"), "vibrate", "(Landroid/os/VibrationEffect;Landroid/media/AudioAttributes;)V") : nullptr;
	if (!CreateWaveform || !VibrateMethod) { return false; }

	const jlongArray Timings = Env->NewLongArray(Pattern.Num());
	if (!Timings) { return false; }
	static_assert(sizeof(jlong) == sizeof(int64));
	Env->SetLongArrayRegion(Timings, 0, Pattern.Num(), reinterpret_cast<const jlong*>(Pattern.GetData()));
	const jobject Effect = Env->CallStaticObjectMethod(EffectClass, CreateWaveform, Timings, DoNotRepeat);
	if (Env->ExceptionCheck()) { return false; }
	const jobject Builder = Env->NewObject(BuilderClass, NewBuilder);
	if (Env->ExceptionCheck()) { return false; }
	Env->CallObjectMethod(Builder, SetUsage, UsageGame);
	if (Env->ExceptionCheck()) { return false; }
	const jobject Attributes = Env->CallObjectMethod(Builder, Build);
	if (Env->ExceptionCheck()) { return false; }
	Env->CallVoidMethod(Vibrator, VibrateMethod, Effect, Attributes);
	return !Env->ExceptionCheck();
}
#endif

void Haptics::Play(EHaptic Haptic)
{
#if PLATFORM_ANDROID
	const TConstArrayView<int64> Pattern = GetPattern(Haptic);
	JNIEnv* Env = Pattern.IsEmpty() ? nullptr : AndroidJavaEnv::GetJavaEnv();
	if (!Env) { return; }
	if (Env->PushLocalFrame(24) != 0)
	{
		Env->ExceptionClear();
		return;
	}
	const bool bAccepted = Vibrate(Env, Pattern);
	if (Env->ExceptionCheck()) { Env->ExceptionClear(); }   // never worth a crash
	Env->PopLocalFrame(nullptr);
	UE_CLOG(!bAccepted, LogRoadCrash, Warning, TEXT("This phone did not accept vibration %d"), static_cast<int32>(Haptic));
#endif
}
