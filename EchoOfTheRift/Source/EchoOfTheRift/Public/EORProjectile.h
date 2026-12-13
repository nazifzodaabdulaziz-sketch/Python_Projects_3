#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EORProjectile.generated.h"

class USphereComponent;
class UProjectileMovementComponent;

UCLASS()
class ECHOOFTHERIFT_API AEORProjectile : public AActor
{
    GENERATED_BODY()

public:
    AEORProjectile();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
    USphereComponent* Collision;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly)
    UProjectileMovementComponent* Movement;

protected:
    UFUNCTION()
    void OnHit(UPrimitiveComponent* HitComponent, AActor* OtherActor,
        UPrimitiveComponent* OtherComponent, FVector NormalImpulse,
        const FHitResult& Hit);
};
