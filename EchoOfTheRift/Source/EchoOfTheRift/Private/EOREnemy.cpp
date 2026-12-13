#include "EOREnemy.h"
#include "AIController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"

AEOREnemy::AEOREnemy()
{
    PrimaryActorTick.bCanEverTick = true;
    AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
    AIControllerClass = AAIController::StaticClass();
    GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
}

void AEOREnemy::BeginPlay()
{
    Super::BeginPlay();
}

void AEOREnemy::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(this, 0);
    if (!PlayerPawn) return;

    const float Distance = FVector::Distance(GetActorLocation(), PlayerPawn->GetActorLocation());
    if (Distance > AttackRange)
    {
        AAIController* ControllerRef = Cast<AAIController>(GetController());
        if (ControllerRef)
        {
            ControllerRef->MoveToActor(PlayerPawn, AttackRange * 0.75f);
        }
    }
}

float AEOREnemy::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent,
    AController* EventInstigator, AActor* DamageCauser)
{
    const float DamageTaken = Super::TakeDamage(
        DamageAmount, DamageEvent, EventInstigator, DamageCauser);

    Health -= DamageTaken;
    if (Health <= 0.0f)
    {
        Destroy();
    }

    return DamageTaken;
}
