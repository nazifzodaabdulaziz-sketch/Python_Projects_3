#include "EORCharacter.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "DrawDebugHelpers.h"
#include "Engine/World.h"
#include "EORProjectile.h"

AEORCharacter::AEORCharacter()
{
    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = 420.0f;
    CameraBoom->bUsePawnControlRotation = true;

    FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    FollowCamera->bUsePawnControlRotation = false;

    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.0f, 540.0f, 0.0f);
}

void AEORCharacter::BeginPlay()
{
    Super::BeginPlay();
}

void AEORCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    PlayerInputComponent->BindAxis("MoveForward", this, &AEORCharacter::MoveForward);
    PlayerInputComponent->BindAxis("MoveRight", this, &AEORCharacter::MoveRight);
    PlayerInputComponent->BindAxis("Turn", this, &AEORCharacter::Turn);
    PlayerInputComponent->BindAxis("LookUp", this, &AEORCharacter::LookUp);
    PlayerInputComponent->BindAction("Fire", IE_Pressed, this, &AEORCharacter::Fire);
    PlayerInputComponent->BindAction("Pulse", IE_Pressed, this, &AEORCharacter::Pulse);
    PlayerInputComponent->BindAction("Pause", IE_Pressed, this, &AEORCharacter::TogglePause);
}

void AEORCharacter::MoveForward(float Value)
{
    if (Value == 0.0f) return;
    const FRotator ControlRotation = Controller ? Controller->GetControlRotation() : GetActorRotation();
    const FRotator YawRotation(0.0f, ControlRotation.Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X), Value);
}

void AEORCharacter::MoveRight(float Value)
{
    if (Value == 0.0f) return;
    const FRotator ControlRotation = Controller ? Controller->GetControlRotation() : GetActorRotation();
    const FRotator YawRotation(0.0f, ControlRotation.Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y), Value);
}

void AEORCharacter::Turn(float Value)
{
    AddControllerYawInput(Value);
}

void AEORCharacter::LookUp(float Value)
{
    AddControllerPitchInput(Value);
}

void AEORCharacter::Fire()
{
    if (!ProjectileClass) return;

    const FVector SpawnLocation = FollowCamera->GetComponentLocation() +
        FollowCamera->GetForwardVector() * 100.0f;
    const FRotator SpawnRotation = FollowCamera->GetComponentRotation();
    FActorSpawnParameters Params;
    Params.Owner = this;
    Params.Instigator = this;
    GetWorld()->SpawnActor<AEORProjectile>(ProjectileClass, SpawnLocation, SpawnRotation, Params);
}

void AEORCharacter::Pulse()
{
    TArray<TEnumAsByte<EObjectTypeQuery>> ObjectTypes;
    ObjectTypes.Add(UEngineTypes::ConvertToObjectType(ECC_Pawn));
    TArray<AActor*> Ignored;
    TArray<AActor*> OutActors;

    UKismetSystemLibrary::SphereOverlapActors(
        this, GetActorLocation(), PulseRadius, ObjectTypes,
        nullptr, Ignored, OutActors);

    DrawDebugSphere(GetWorld(), GetActorLocation(), PulseRadius, 32,
        FColor::Cyan, false, 1.0f);

    for (AActor* Actor : OutActors)
    {
        if (Actor && Actor != this)
        {
            Actor->SetActorScale3D(FVector(1.12f));
            FTimerHandle TimerHandle;
            GetWorldTimerManager().SetTimer(TimerHandle, [Actor]() {
                if (IsValid(Actor)) Actor->SetActorScale3D(FVector::OneVector);
            }, 0.25f, false);
        }
    }
}

void AEORCharacter::TogglePause()
{
    APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
    if (PC)
    {
        PC->SetPause(!UGameplayStatics::IsGamePaused(this));
    }
}
