#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "EORCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;

UCLASS()
class ECHOOFTHERIFT_API AEORCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AEORCharacter();

    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
    USpringArmComponent* CameraBoom;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
    UCameraComponent* FollowCamera;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat")
    TSubclassOf<class AEORProjectile> ProjectileClass;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
    float PulseRadius = 800.0f;

protected:
    virtual void BeginPlay() override;

    void MoveForward(float Value);
    void MoveRight(float Value);
    void Turn(float Value);
    void LookUp(float Value);
    void Fire();
    void Pulse();
    void TogglePause();
};
