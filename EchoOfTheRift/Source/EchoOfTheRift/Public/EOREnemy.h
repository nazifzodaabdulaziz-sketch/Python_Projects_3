#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "EOREnemy.generated.h"

UCLASS()
class ECHOOFTHERIFT_API AEOREnemy : public ACharacter
{
    GENERATED_BODY()

public:
    AEOREnemy();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual float TakeDamage(float DamageAmount, struct FDamageEvent const& DamageEvent,
        class AController* EventInstigator, AActor* DamageCauser) override;

protected:
    UPROPERTY(EditAnywhere, Category = "Enemy")
    float MoveSpeed = 180.0f;

    UPROPERTY(EditAnywhere, Category = "Enemy")
    float Health = 100.0f;

    UPROPERTY(EditAnywhere, Category = "Enemy")
    float AttackRange = 120.0f;
};
